from django.db import models


class Cliente(models.Model):
    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=120)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20)

    def __str__(self):
        return self.nombre


class CategoriaServicio(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField()
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Vehiculo(models.Model):
    patente = models.CharField(max_length=10, unique=True)
    marca = models.CharField(max_length=80)
    modelo = models.CharField(max_length=80)
    anio = models.IntegerField()
    propietario = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='vehiculos'
    )

    def __str__(self):
        return self.patente


class OrdenTrabajo(models.Model):
    ESTADOS = [
        ('INGRESADA', 'Ingresada'),
        ('EN_REPARACION', 'En reparación'),
        ('FINALIZADA', 'Finalizada'),
    ]

    folio = models.CharField(max_length=30, unique=True)

    vehiculo = models.ForeignKey(
        Vehiculo,
        on_delete=models.PROTECT,
        related_name='ordenes'
    )

    categoria = models.ForeignKey(
        CategoriaServicio,
        on_delete=models.PROTECT,
        related_name='ordenes'
    )

    diagnostico = models.TextField(blank=True)
    costo_total = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='INGRESADA'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.folio
