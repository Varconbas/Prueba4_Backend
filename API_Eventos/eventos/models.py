from django.contrib.auth.models import User
from django.db import models

# Create your models here.

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class Etiqueta(models.Model):
    nombre = models.CharField(max_length=100)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.nombre

class Evento(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    lugar = models.CharField(max_length=200)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='eventos',
        null=True, 
        blank=True)
    etiquetas = models.ManyToManyField(
        Etiqueta,
        related_name='eventos', 
        blank=True)
    organizador = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='eventos')

    def __str__(self):
        return self.titulo
