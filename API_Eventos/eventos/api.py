from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.response import Response

from .models import Categoria, Etiqueta, Evento
from .pagination import PaginacionEventos
from .permissions import EsOrganizadorOSoloLectura
from .serializers import (CategoriaSerializer, EtiquetaSerializer,
                          EventoSerializer, RegistroSerializer,
                          UsuarioSerializer)


class RegistroView(generics.CreateAPIView):                  # A1
    serializer_class = RegistroSerializer
    permission_classes = [permissions.AllowAny]


class PerfilView(generics.RetrieveAPIView):                  # A4
    serializer_class = UsuarioSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class CategoriaViewSet(viewsets.ModelViewSet):               # K1-K5
    queryset = Categoria.objects.order_by('nombre')
    serializer_class = CategoriaSerializer

    def destroy(self, request, *args, **kwargs):
        categoria = self.get_object()
        if categoria.eventos.exists():
            return Response(
                {'detail': 'No se puede eliminar: tiene eventos asociados.'},
                status=status.HTTP_409_CONFLICT)
        return super().destroy(request, *args, **kwargs)


class EtiquetaListCreateView(generics.ListCreateAPIView):    # T1, T2  🔶 nota 1
    queryset = Etiqueta.objects.order_by('nombre')
    serializer_class = EtiquetaSerializer


class EventoViewSet(viewsets.ModelViewSet):                  # E1-E6
    serializer_class = EventoSerializer
    pagination_class = PaginacionEventos
    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        EsOrganizadorOSoloLectura]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'descripcion', 'lugar']
    ordering_fields = ['titulo', 'id']
    ordering = ['titulo']

    def get_queryset(self):
        queryset = Evento.objects \
            .select_related('categoria', 'organizador') \
            .prefetch_related('etiquetas')
        categoria = self.request.query_params.get('categoria')
        if categoria and categoria.isdigit():
            queryset = queryset.filter(categoria_id=categoria)
        if (self.request.query_params.get('mios') == '1'
                and self.request.user.is_authenticated):
            queryset = queryset.filter(organizador=self.request.user)
        return queryset

    def perform_create(self, serializer):
        serializer.save(organizador=self.request.user)