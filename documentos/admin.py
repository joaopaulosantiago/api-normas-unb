from django.contrib import admin
from .models import Documento, Unidade


@admin.register(Unidade)
class UnidadeAdmin(admin.ModelAdmin):
    list_display = ("sigla", "nome")
    search_fields = ("sigla", "nome")

@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "unidade", "ano", "status", "nivel_acesso")
    list_filter = ("tipo", "status", "nivel_acesso")
    search_fields = ("titulo", "unidade__sigla", "unidade__nome", "numero")
    autocomplete_fields = ("unidade",)  # busca em vez de lista com 1.092 itens
    