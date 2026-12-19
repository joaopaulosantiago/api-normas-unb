from django.contrib import admin

from .models import Documento


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "unidade", "ano", "status", "nivel_acesso")
    list_filter = ("tipo", "status", "nivel_acesso")
    search_fields = ("titulo", "unidade", "numero")