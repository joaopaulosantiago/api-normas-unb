from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Documento
from .serializers import DocumentoSerializer, PerguntaSerializer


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


class PerguntarView(APIView):
    """Responde a uma pergunta. Por enquanto, a resposta é fixa."""

    def post(self, request):
        dados = PerguntaSerializer(data=request.data)
        dados.is_valid(raise_exception=True)  # inválido: devolve 400 e para aqui
        pergunta = dados.validated_data["question"]
        return Response({
            "answer": f"Resposta de teste da API para: {pergunta}",
            "sources": [
                {"title": "Documento de teste", "page": 1, "snippet": "Trecho.", "distance": 0.1}
            ],
        })

class DocumentoListaView(generics.ListCreateAPIView):
    """GET lista os documentos; POST cadastra um novo."""

    queryset = Documento.objects.all()
    serializer_class = DocumentoSerializer
    filterset_fields = ["tipo", "status", "nivel_acesso", "unidade", "ano"]  # valor exato
    search_fields = ["titulo", "numero", "unidade"]  # texto parecido
    ordering_fields = ["titulo", "ano", "validade", "criado_em"]  # ordens permitidas
    ordering = ["-criado_em"]  # ordem padrão