from django.core.management.base import BaseCommand
from django.db import transaction

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class Command(BaseCommand):
    help = 'Carga los datos de prueba de RutaSur.'

    @transaction.atomic
    def handle(self, *args, **options):
        clientes = []

        datos_clientes = [
            ('12345678-5', 'Ana Pérez', 'ana@example.com', '+56911111111'),
            ('11111111-1', 'Bruno Soto', 'bruno@example.com', '+56922222222'),
            ('22222222-2', 'Carla Rojas', 'carla@example.com', '+56933333333'),
        ]

        for rut, nombre, correo, telefono in datos_clientes:
            cliente, _ = Cliente.objects.get_or_create(
                rut=rut,
                defaults={
                    'nombre': nombre,
                    'correo': correo,
                    'telefono': telefono,
                },
            )
            clientes.append(cliente)

        categorias = []

        datos_categorias = [
            (
                'Mantención preventiva',
                'Cambio de aceite, filtros y revisión general.',
                True,
            ),
            (
                'Frenos',
                'Revisión y reparación del sistema de frenos.',
                True,
            ),
            (
                'Diagnóstico electrónico',
                'Detección de fallas mediante escáner.',
                False,
            ),
        ]

        for nombre, descripcion, activa in datos_categorias:
            categoria, _ = CategoriaServicio.objects.get_or_create(
                nombre=nombre,
                defaults={
                    'descripcion': descripcion,
                    'activa': activa,
                },
            )
            categorias.append(categoria)

        vehiculos = []

        datos_vehiculos = [
            ('ABCD12', 'Toyota', 'Yaris', 2020, clientes[0]),
            ('EFGH34', 'Kia', 'Rio', 2021, clientes[1]),
            ('IJKL56', 'Nissan', 'Versa', 2022, clientes[2]),
            ('MNOP78', 'Hyundai', 'Accent', 2023, clientes[0]),
        ]

        for patente, marca, modelo, anio, propietario in datos_vehiculos:
            vehiculo, _ = Vehiculo.objects.get_or_create(
                patente=patente,
                defaults={
                    'marca': marca,
                    'modelo': modelo,
                    'anio': anio,
                    'propietario': propietario,
                },
            )
            vehiculos.append(vehiculo)

        datos_ordenes = [
            (
                'OT-001', vehiculos[0], categorias[0],
                'Pendiente de revisión general.',
                '35000.00', 'INGRESADA',
            ),
            (
                'OT-002', vehiculos[1], categorias[1],
                'Cambio de pastillas de freno en proceso.',
                '60000.00', 'EN_REPARACION',
            ),
            (
                'OT-003', vehiculos[2], categorias[0],
                'Cambio de aceite y filtros completado.',
                '45000.00', 'FINALIZADA',
            ),
            (
                'OT-004', vehiculos[3], categorias[1],
                'Pendiente de inspección del sistema de frenos.',
                '50000.00', 'INGRESADA',
            ),
            (
                'OT-005', vehiculos[0], categorias[1],
                'Reparación de discos de freno en proceso.',
                '80000.00', 'EN_REPARACION',
            ),
            (
                'OT-006', vehiculos[1], categorias[0],
                'Mantención general realizada sin observaciones.',
                '55000.00', 'FINALIZADA',
            ),
        ]

        for folio, vehiculo, categoria, diagnostico, costo, estado in datos_ordenes:
            OrdenTrabajo.objects.get_or_create(
                folio=folio,
                defaults={
                    'vehiculo': vehiculo,
                    'categoria': categoria,
                    'diagnostico': diagnostico,
                    'costo_total': costo,
                    'estado': estado,
                },
            )

        self.stdout.write(
            self.style.SUCCESS('Datos de prueba cargados correctamente.')
        )
