from rest_framework import generics

from .models import Documento
from .serializers import DocumentoSerializer


class DocumentoListaView(generics.ListCreateAPIView):
    """GET lista os documentos; POST cadastra um novo."""

    queryset = Documento.objects.all()
    serializer_class = DocumentoSerializer


class DocumentoDetalheView(generics.RetrieveUpdateAPIView):
    """GET mostra um documento; PUT e PATCH alteram.

    Não há DELETE de propósito: documento antigo vira "revogado", não é apagado.
    """

    queryset = Documento.objects.all()
    serializer_class = DocumentoSerializer