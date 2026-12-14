from django.contrib.auth.models import Group, User
from rest_framework.test import APITestCase

from .models import CategoriaServicio, Cliente, OrdenTrabajo, Vehiculo


class RutaSurTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user('admin_prueba')
        cls.admin.groups.add(Group.objects.create(name='Administrador'))
        cls.tecnico = User.objects.create_user('tecnico_prueba')
        cls.tecnico.groups.add(Group.objects.create(name='Tecnico'))
        cliente = Cliente.objects.create(
            rut='12345678-K', nombre='Ejemplo', correo='a@example.com', telefono='123'
        )
        vehiculo = Vehiculo.objects.create(
            patente='AB1234', marca='Marca', modelo='Modelo', anio=2024, propietario=cliente
        )
        cls.categoria = CategoriaServicio.objects.create(nombre='Motor', descripcion='Revisión')
        cls.datos = {
            'vehiculo': vehiculo.pk, 'categoria': cls.categoria.pk,
            'folio': 'OT-1', 'costo_total': '10.00',
        }

    def setUp(self):
        self.client.force_authenticate(self.admin)

    def test_tecnico(self):
        self.client.force_authenticate(self.tecnico)
        for recurso in ('clientes', 'categorias', 'vehiculos', 'ordenes'):
            ruta = f'/api/{recurso}/'
            self.assertEqual(self.client.get(ruta).status_code, 200)
            self.assertEqual(self.client.delete(ruta + '1/').status_code, 403)
            if recurso != 'ordenes':
                self.assertEqual(self.client.post(ruta, {}, format='json').status_code, 403)
                for metodo in (self.client.put, self.client.patch):
                    self.assertEqual(metodo(ruta + '1/', {}, format='json').status_code, 403)
        creada = self.client.post('/api/ordenes/', self.datos, format='json')
        self.assertEqual(creada.status_code, 201)
        ruta = f"/api/ordenes/{creada.data['id']}/"
        for metodo in (self.client.put, self.client.patch):
            self.assertEqual(metodo(ruta, self.datos, format='json').status_code, 200)

    def test_proteccion_y_actualizacion_parcial(self):
        creada = self.client.post('/api/ordenes/', self.datos, format='json')
        ruta = f"/api/ordenes/{creada.data['id']}/"
        for recurso, modelo in [('clientes', Cliente), ('categorias', CategoriaServicio),
                                ('vehiculos', Vehiculo)]:
            respuesta = self.client.delete(f'/api/{recurso}/{modelo.objects.get().pk}/')
            self.assertEqual(respuesta.status_code, 400)
            self.assertIn('órdenes', respuesta.json()['detail'])
        for largo, codigo in [(14, 400), (15, 200)]:
            datos = {'estado': 'FINALIZADA', 'diagnostico': 'x' * largo}
            self.assertEqual(self.client.patch(ruta, datos, format='json').status_code, codigo)
        self.categoria.activa = False
        self.categoria.save()
        respuesta = self.client.patch(ruta, {'costo_total': 20}, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('categoria', respuesta.json())
        self.assertEqual(OrdenTrabajo.objects.get().costo_total, 10)

    def test_errores_json(self):
        self.assertEqual(self.client.get('/api/categorias/?activa=otro').status_code, 400)
        respuesta = self.client.get('/api/clientes/99999/')
        self.assertEqual(respuesta.status_code, 404)
        self.assertIn('No se encontró', respuesta.json()['detail'])
        respuesta = self.client.post('/api/clientes/', '{', content_type='application/json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('JSON válido', respuesta.json()['detail'])
        self.client.force_authenticate(None)
        for cabecera in ('', 'Bearer invalido'):
            respuesta = self.client.get('/api/clientes/', HTTP_AUTHORIZATION=cabecera)
            self.assertEqual(respuesta.status_code, 401)
            self.assertIn('token', respuesta.json()['detail'])

    def test_normalizacion_y_duplicados(self):
        ruta = '/api/clientes/'
        datos = {'rut': '12.345.678-k', 'correo': 'A@example.com',
                 'telefono': '123', 'nombre': 'Otro'}
        respuesta = self.client.post(ruta, datos, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(set(respuesta.json()), {'rut', 'correo'})
        datos.update(rut='11.111.111-k', correo='B@example.com')
        respuesta = self.client.post(ruta, datos, format='json')
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.data['rut'], '11111111-K')
        self.assertEqual(respuesta.data['correo'], 'b@example.com')
