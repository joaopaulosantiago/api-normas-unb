from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .limites import LimiteLogin

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="docs")),  # o endereço puro abre a documentação
    path("admin/", admin.site.urls),
    path(
        "v1/token/",
        TokenObtainPairView.as_view(throttle_classes=[LimiteLogin]),
        name="token",
    ),
    path("v1/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    path("v1/", include("documentos.urls")),
]
