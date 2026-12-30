from django.core.exceptions import ValidationError
from django.db import models
from pgvector.django import VectorField

from .arquivos import calcular_hash, conferir_pdf


class Unidade(models.Model):
    """Unidade da UnB, com a mesma sigla usada no SEI."""

    sigla = models.CharField("sigla", max_length=50, unique=True)  # não repete
    nome = models.CharField("nome", max_length=200)

    class Meta:
        ordering = ["sigla"]
        verbose_name = "unidade"
        verbose_name_plural = "unidades"

    def __str__(self):
        return f"{self.sigla} - {self.nome}"


class Documento(models.Model):
    """Ficha de um documento da base de normas.

    Nesta etapa guarda só os metadados. O arquivo e o hash entram na etapa 5.
    """

    # Listas fechadas: o 1º valor vai para o banco, o 2º aparece na tela.
    class Tipo(models.TextChoices):
        RESOLUCAO = "resolucao", "Resolução"
        INSTRUCAO_NORMATIVA = "instrucao_normativa", "Instrução normativa"
        ATO = "ato", "Ato"
        CIRCULAR = "circular", "Circular"
        EDITAL = "edital", "Edital"
        REGULAMENTO = "regulamento", "Regulamento"
        MANUAL = "manual", "Manual ou tutorial"
        CALENDARIO = "calendario", "Calendário"
        OUTRO = "outro", "Outro"

    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        VIGENTE = "vigente", "Vigente"
        REVOGADO = "revogado", "Revogado"
        EXPIRADO = "expirado", "Expirado"

    class NivelAcesso(models.TextChoices):
        PUBLICO = "publico", "Público"
        INTERNO = "interno", "Interno"
        FORA = "fora", "Fora da base"

    # Obrigatórios: você preenche.
    titulo = models.CharField("título", max_length=255)
    tipo = models.CharField("tipo", max_length=30, choices=Tipo.choices)

    # Opcionais. Texto usa só blank=True (vazio vira ""); número e data precisam de null=True.
    unidade = models.ForeignKey(
        Unidade,
        verbose_name="unidade",
        on_delete=models.PROTECT,  # não deixa apagar unidade em uso
        related_name="documentos",
        null=True,
        blank=True,
    )
    numero = models.CharField("número", max_length=20, blank=True)
    ano = models.PositiveIntegerField("ano", null=True, blank=True)
    origem = models.CharField("origem", max_length=255, blank=True)
    validade = models.DateField("validade", null=True, blank=True)

    # Obrigatórios com valor padrão: nunca ficam vazios, mas você não precisa digitar.
    status = models.CharField(
        "status", max_length=20, choices=Status.choices, default=Status.PENDENTE
    )
    nivel_acesso = models.CharField(
        "nível de acesso",
        max_length=20,
        choices=NivelAcesso.choices,
        default=NivelAcesso.INTERNO,  # regra: na dúvida, interno
    )

    arquivo = models.FileField(
        "arquivo PDF", upload_to="documentos/", blank=True, validators=[conferir_pdf]
    )
    hash = models.CharField("hash", max_length=64, unique=True, null=True, editable=False)
    hash_processado = models.CharField(max_length=64, blank=True, editable=False)
    versao_leitura = models.PositiveIntegerField(default=0, editable=False)

    # Preenchidos pelo Django.
    criado_em = models.DateTimeField("criado em", auto_now_add=True)
    atualizado_em = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ["-criado_em"]  # mais recentes primeiro
        verbose_name = "documento"
        verbose_name_plural = "documentos"

    def __str__(self):
        return self.titulo

    def clean(self):
        """Calcula o hash e recusa um PDF que já está na base."""
        super().clean()
        self.hash = calcular_hash(self.arquivo) if self.arquivo else None
        if self.hash:
            repetido = Documento.objects.filter(hash=self.hash).exclude(pk=self.pk).first()
            if repetido:
                raise ValidationError({"arquivo": f"Este PDF já está no documento {repetido.pk}."})

class Trecho(models.Model):
    """Pedaço do texto de um documento, com o vetor do seu significado."""

    documento = models.ForeignKey(Documento, on_delete=models.CASCADE, related_name="trechos")
    pagina = models.PositiveIntegerField("página")
    ordem = models.PositiveIntegerField("ordem")
    texto = models.TextField("texto")
    vetor = VectorField(dimensions=1024)  # tamanho do vetor do bge-m3

    class Meta:
        ordering = ["documento", "ordem"]
        verbose_name = "trecho"
        verbose_name_plural = "trechos"

    def __str__(self):
        return f"{self.documento} - p. {self.pagina}"