from django.urls import path

from . import views

app_name = "documentos"

urlpatterns = [
    path("documentos/", views.DocumentoListaView.as_view(), name="lista"),
    path("documentos/<int:pk>/", views.DocumentoDetalheView.as_view(), name="detalhe"),
    path("normas/perguntar/", views.PerguntarView.as_view(), name="perguntar"),
    path("normas/buscar/", views.BuscarView.as_view(), name="buscar"),    
]