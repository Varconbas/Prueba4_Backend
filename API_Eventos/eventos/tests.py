from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Categoria, Evento

URL = '/api/v1/eventos/'


class EventoAPITests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', password='ClaveSegura.2026')
        self.beto = User.objects.create_user('beto', password='ClaveSegura.2026')
        self.categoria = Categoria.objects.create(nombre='Música')
        self.evento = Evento.objects.create(
            titulo='Festival de jazz',
            descripcion='Tarde de jazz con bandas locales',
            lugar='Parque Central', categoria=self.categoria,
            organizador=self.ana)
        self.detalle = f'{URL}{self.evento.pk}/'
        self.datos = {'titulo': 'Feria de libros',
                      'descripcion': 'Feria anual de libros usados',
                      'lugar': 'Plaza'}

    def test_listar_es_publico_y_trae_el_formato(self):
        r = self.client.get(URL)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(set(r.data['results'][0]), {
            'id', 'titulo', 'descripcion', 'lugar', 'categoria',
            'categoria_detalle', 'etiquetas', 'etiquetas_detalle',
            'organizador'})

    def test_crear_sin_token_da_401(self):
        self.assertEqual(self.client.post(URL, self.datos).status_code, 401)

    def test_organizador_sale_del_token(self):
        self.client.force_authenticate(self.ana)
        r = self.client.post(URL, {**self.datos, 'organizador': 'beto'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['organizador'], 'ana')
        self.assertIsNone(r.data['categoria'])
        self.assertEqual(r.data['etiquetas'], [])

    def test_titulo_corto_con_espacios_da_400(self):
        self.client.force_authenticate(self.ana)
        r = self.client.post(URL, {**self.datos, 'titulo': '  ab '})
        self.assertEqual(r.status_code, 400)
        self.assertIn('titulo', r.data)

    def test_otro_usuario_edita_y_da_403(self):
        self.client.force_authenticate(self.beto)
        r = self.client.patch(self.detalle, {'lugar': 'Otro'})
        self.assertEqual(r.status_code, 403)

    def test_evento_inexistente_da_404(self):
        self.assertEqual(self.client.get(f'{URL}9999/').status_code, 404)

    def test_categoria_con_eventos_da_409(self):
        self.client.force_authenticate(self.ana)
        r = self.client.delete(f'/api/v1/categorias/{self.categoria.pk}/')
        self.assertEqual(r.status_code, 409)