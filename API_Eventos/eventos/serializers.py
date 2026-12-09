from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Categoria, Etiqueta, Evento

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class RegistroSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label='Confirmar contraseña')

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {'password2': 'Las contraseñas no coinciden.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)   # cifra la clave


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']


class EtiquetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Etiqueta
        fields = ['id', 'nombre']


class EventoSerializer(serializers.ModelSerializer):
    categoria_detalle = CategoriaSerializer(source='categoria', read_only=True)
    etiquetas_detalle = EtiquetaSerializer(
        source='etiquetas', many=True, read_only=True)
    organizador = serializers.ReadOnlyField(source='organizador.username')

    class Meta:
        model = Evento
        fields = ['id', 'titulo', 'descripcion', 'lugar',
                  'categoria', 'categoria_detalle',
                  'etiquetas', 'etiquetas_detalle', 'organizador']

    def validate_titulo(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                'El título debe tener al menos 3 caracteres.')
        return value.strip()

    def validate(self, attrs):
        descripcion = attrs.get('descripcion')
        if descripcion is not None and len(descripcion.strip()) < 10:
            raise serializers.ValidationError(
                {'descripcion': 'La descripción debe tener al menos 10 caracteres.'})
        return attrs