"""Busca por significado nos trechos dos documentos."""

from django.db.models import Q
from django.utils import timezone
from openai import OpenAIError
from pgvector.django import CosineDistance
from rest_framework.exceptions import APIException

from .ingestao import gerar_vetores
from .models import Documento, Trecho


class IAIndisponivel(APIException):
    """O serviço de IA não respondeu. Não é culpa de quem pediu."""

    status_code = 503
    default_detail = "O serviço de IA não respondeu."


def buscar_trechos(pergunta, documentos, quantidade=5):
    """Devolve os trechos com significado mais próximo da pergunta."""
    try:
        vetor = gerar_vetores([pergunta])[0]
    except OpenAIError as erro:
        raise IAIndisponivel() from erro

    # Só entra na resposta o que está valendo hoje
    em_vigor = (
        documentos.filter(status=Documento.Status.VIGENTE)
        .exclude(nivel_acesso=Documento.NivelAcesso.FORA)
        .filter(Q(validade__isnull=True) | Q(validade__gte=timezone.localdate()))
    )
    return (
        Trecho.objects.filter(documento__in=em_vigor)
        .select_related("documento")
        .annotate(distancia=CosineDistance("vetor", vetor))
        .order_by("distancia")[:quantidade]
    )
