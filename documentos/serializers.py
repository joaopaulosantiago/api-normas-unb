from django.core.exceptions import ValidationError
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
            "validade", "status", "nivel_acesso", "arquivo", "hash",
            "criado_em", "atualizado_em",
        ]
        read_only_fields = ["id", "hash", "criado_em", "atualizado_em"]
        extra_kwargs = {"arquivo": {"write_only": True}}  # recebe, mas não devolve

    def validate(self, dados):
        """Usa a mesma conferência de PDF repetido do model."""
        if "arquivo" in dados:
            rascunho = Documento(pk=getattr(self.instance, "pk", None), arquivo=dados["arquivo"])
            try:
                rascunho.clean()
            except ValidationError as erro:
                raise serializers.ValidationError(erro.message_dict) from erro
            dados["hash"] = rascunho.hash
        return dados


class MensagemSerializer(serializers.Serializer):
    """Uma mensagem anterior da conversa."""

    role = serializers.ChoiceField(choices=["user", "assistant"])
    content = serializers.CharField(max_length=8000)


class PerguntaSerializer(serializers.Serializer):
    """Valida a pergunta. Não tem model: nada é gravado."""

    question = serializers.CharField(max_length=4000)
    # Opcional: a conversa até aqui, para entender "e no segundo semestre?"
    messages = MensagemSerializer(many=True, required=False, max_length=10)


class BuscaSerializer(serializers.Serializer):
    """Valida os parâmetros da busca."""

    q = serializers.CharField(max_length=500)
    quantidade = serializers.IntegerField(min_value=1, max_value=20, default=5)

# Só para a documentação: mostram no Swagger o formato das respostas.
class FonteSerializer(serializers.Serializer):
    title = serializers.CharField()
    page = serializers.IntegerField()
    snippet = serializers.CharField()
    distance = serializers.FloatField()


class RespostaSerializer(serializers.Serializer):
    answer = serializers.CharField()
    sources = FonteSerializer(many=True)


class ResultadoSerializer(serializers.Serializer):
    documento_id = serializers.IntegerField()
    titulo = serializers.CharField()
    pagina = serializers.IntegerField()
    texto = serializers.CharField()
    similaridade = serializers.FloatField()
    origem = serializers.CharField()


class ResultadosSerializer(serializers.Serializer):
    resultados = ResultadoSerializer(many=True)
