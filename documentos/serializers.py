from rest_framework import serializers

from .models import Documento


class DocumentoSerializer(serializers.ModelSerializer):
    """Converte Documento <-> JSON e valida os dados recebidos."""

    class Meta:
        model = Documento
        fields = [
            "id", "titulo", "tipo", "unidade", "numero", "ano", "origem",
            "validade", "status", "nivel_acesso", "criado_em", "atualizado_em",
        ]
        read_only_fields = ["id", "criado_em", "atualizado_em"]


class PerguntaSerializer(serializers.Serializer):
    """Valida a pergunta. Não tem model: nada é gravado."""

    question = serializers.CharField(max_length=4000)