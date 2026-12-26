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
        # Aparecem na resposta, mas o cliente não pode enviar.
        read_only_fields = ["id", "criado_em", "atualizado_em"]