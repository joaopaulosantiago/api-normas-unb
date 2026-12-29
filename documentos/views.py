from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .busca import buscar_trechos
from .models import Documento
from .resposta import responder
from .serializers import (
    BuscaSerializer,
    DocumentoSerializer,
    PerguntaSerializer,
    RespostaSerializer,
    ResultadosSerializer,
)

def documentos_visiveis(usuario):
    """Sem login, vê públicos e internos já revisados; com login, todos."""
    documentos = Documento.objects.select_related("unidade")
    if usuario.is_authenticated:
        return documentos
    return documentos.exclude(nivel_acesso=Documento.NivelAcesso.FORA).exclude(
        status=Documento.Status.PENDENTE
    )


class DocumentoListaView(generics.ListCreateAPIView):
    """GET lista os documentos; POST cadastra um novo."""

    serializer_class = DocumentoSerializer
    filterset_fields = ["tipo", "status", "nivel_acesso", "unidade__sigla", "ano"]
    search_fields = ["titulo", "numero", "unidade__sigla", "unidade__nome"]
    ordering_fields = ["titulo", "ano", "validade", "criado_em"]
    ordering = ["-criado_em"]

    def get_queryset(self):
        return documentos_visiveis(self.request.user)  # aqui a regra é usada


class DocumentoDetalheView(generics.RetrieveUpdateAPIView):
    """GET mostra um documento; PUT e PATCH alteram.

    Não há DELETE de propósito: documento antigo vira "revogado", não é apagado.
    """

    serializer_class = DocumentoSerializer

    def get_queryset(self):
        return documentos_visiveis(self.request.user)


class PerguntarView(APIView):
    """Responde a uma pergunta com base nas normas, citando as fontes."""

    permission_classes = [IsAuthenticated]  # ocupa o modelo de linguagem
    throttle_scope = "ia"

    @extend_schema(request=PerguntaSerializer, responses=RespostaSerializer, tags=["normas (IA)"])
    def post(self, request):
        dados = PerguntaSerializer(data=request.data)
        dados.is_valid(raise_exception=True)  # inválido: devolve 400 e para aqui
        return Response(
            responder(
                dados.validated_data["question"],
                documentos_visiveis(request.user),
                dados.validated_data.get("messages", ()),
            )
        )


class BuscarView(APIView):
    """Busca trechos por significado. Exemplo: ?q=horas complementares"""

    permission_classes = [AllowAny]  # leitura é livre
    throttle_scope = "ia"

    @extend_schema(
        parameters=[BuscaSerializer], responses=ResultadosSerializer, tags=["normas (IA)"]
    )
    def get(self, request):
        dados = BuscaSerializer(data=request.query_params)
        dados.is_valid(raise_exception=True)
        trechos = buscar_trechos(
            dados.validated_data["q"],
            documentos_visiveis(request.user),
            dados.validated_data["quantidade"],
        )
        return Response({
            "resultados": [
                {
                    "documento_id": trecho.documento_id,
                    "titulo": trecho.documento.titulo,
                    "pagina": trecho.pagina,
                    "texto": trecho.texto,
                    "similaridade": round(1 - trecho.distancia, 3),
                    "origem": trecho.documento.origem,
                }
                for trecho in trechos
            ]
        })
