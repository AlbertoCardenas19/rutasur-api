import re

from rest_framework import serializers

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'
        extra_kwargs = {
            'rut': {
                'validators': [],
                'trim_whitespace': False,
            },
            'correo': {
                'validators': [],
            },
        }

    def validate_rut(self, value):

        if any(caracter.isspace() for caracter in value):
            raise serializers.ValidationError(
                'El RUT no puede contener espacios.'
            )

        # Ejemplo: 12.345.678-k pasa a 12345678-K.
        value = value.replace('.', '').upper()

        if not re.fullmatch(r'[0-9]{7,8}-[0-9K]', value):
            raise serializers.ValidationError(
                'El RUT debe tener 7 u 8 dígitos, guion y dígito verificador.'
            )

        clientes = Cliente.objects.filter(rut=value)

        if self.instance:
            clientes = clientes.exclude(pk=self.instance.pk)

        if clientes.exists():
            raise serializers.ValidationError(
                'Este RUT ya está registrado.'
            )

        return value

    def validate_correo(self, value):
        value = value.lower()

        clientes = Cliente.objects.filter(correo__iexact=value)

        if self.instance:
            clientes = clientes.exclude(pk=self.instance.pk)

        if clientes.exists():
            raise serializers.ValidationError(
                'Este correo ya está registrado.'
            )

        return value


class CategoriaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaServicio
        fields = '__all__'
        extra_kwargs = {
            'nombre': {'error_messages': {'unique': 'Ya existe una categoría con este nombre.'}},
        }


class VehiculoSerializer(serializers.ModelSerializer):
    propietario_nombre = serializers.CharField(
        source='propietario.nombre',
        read_only=True,
    )

    class Meta:
        model = Vehiculo
        fields = '__all__'
        extra_kwargs = {
            'patente': {
                'validators': [],
            },
        }

    def validate_patente(self, value):
        value = value.upper()

        if not re.fullmatch(r'[A-Z0-9]{6,10}', value):
            raise serializers.ValidationError(
                'La patente debe tener entre 6 y 10 letras o números.'
            )

        vehiculos = Vehiculo.objects.filter(patente=value)

        if self.instance:
            vehiculos = vehiculos.exclude(pk=self.instance.pk)

        if vehiculos.exists():
            raise serializers.ValidationError(
                'Esta patente ya está registrada.'
            )

        return value

    def validate_anio(self, value):
        if not 1960 <= value <= 2027:
            raise serializers.ValidationError(
                'El año debe estar entre 1960 y 2027.'
            )

        return value


class OrdenTrabajoSerializer(serializers.ModelSerializer):
    vehiculo_patente = serializers.CharField(
        source='vehiculo.patente',
        read_only=True,
    )
    categoria_nombre = serializers.CharField(
        source='categoria.nombre',
        read_only=True,
    )

    class Meta:
        model = OrdenTrabajo
        fields = '__all__'
        read_only_fields = ['fecha_creacion']
        extra_kwargs = {
            'folio': {'error_messages': {'unique': 'Ya existe una orden con este folio.'}},
            'estado': {'error_messages': {
                'invalid_choice': 'Usa INGRESADA, EN_REPARACION o FINALIZADA.',
            }},
        }

    def validate_costo_total(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'El costo total debe ser mayor a 0.'
            )

        return value

    def validate(self, attrs):

        categoria = attrs.get('categoria')
        estado = attrs.get('estado')
        diagnostico = attrs.get('diagnostico')

        if self.instance:
            if categoria is None:
                categoria = self.instance.categoria

            if estado is None:
                estado = self.instance.estado

            if diagnostico is None:
                diagnostico = self.instance.diagnostico

        if categoria is not None and not categoria.activa:
            raise serializers.ValidationError({
                'categoria': (
                    'No se puede crear ni actualizar una orden '
                    'con una categoría inactiva.'
                )
            })

        if estado == 'FINALIZADA':
            if len((diagnostico or '').strip()) < 15:
                raise serializers.ValidationError({
                    'diagnostico': (
                        'Una orden finalizada requiere un diagnóstico '
                        'de al menos 15 caracteres.'
                    )
                })

        return attrs
