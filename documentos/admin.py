from django.contrib import admin
from django.db.models import Count

from .ingestao import VERSAO
from .models import Documento, Unidade


@admin.register(Unidade)
class UnidadeAdmin(admin.ModelAdmin):
    list_display = ("sigla", "nome")
    search_fields = ("sigla", "nome")


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "unidade", "ano", "status", "nivel_acesso", "leitura")
    list_filter = ("tipo", "status", "nivel_acesso")
    search_fields = ("titulo", "unidade__sigla", "unidade__nome", "numero")
    autocomplete_fields = ("unidade",)  # busca em vez de lista com 1.092 itens

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total_trechos=Count("trechos"))

    @admin.display(description="leitura do PDF")
    def leitura(self, documento):
        """Mostra se o PDF já virou trechos que a busca consegue encontrar."""
        if not documento.arquivo:
            return "Sem PDF"
        if documento.hash_processado != documento.hash or documento.versao_leitura != VERSAO:
            return "Na fila"
        if not documento.total_trechos:
            return "Sem texto (escaneado?)"
        return f"Lido ({documento.total_trechos} trechos)"
