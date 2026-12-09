from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import api

router = DefaultRouter()
router.register('categorias', api.CategoriaViewSet, basename='categoria')
router.register('eventos', api.EventoViewSet, basename='evento')

urlpatterns = [
    path('', include(router.urls)),
    path('etiquetas/', api.EtiquetaListCreateView.as_view()),
    path('auth/register/', api.RegistroView.as_view()),
    path('auth/token/', TokenObtainPairView.as_view()),
    path('auth/token/refresh/', TokenRefreshView.as_view()),
    path('auth/profile/', api.PerfilView.as_view()),
]