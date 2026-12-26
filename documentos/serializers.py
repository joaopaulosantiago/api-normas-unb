from rest_framework import serializers
from .models import Documento, Unidade

class DocumentoSerializer(serializers.ModelSerializer):
    """Converte Documento <-> JSON e valida os dados recebidos."""

    # No JSON aparece a sigla ("CEPE"), e não o número da linha.
    unidade = serializers.SlugRelatedField(
        slug_field="sigla", queryset=Unidade.objects.all(), required=False, allow_null=True
    )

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