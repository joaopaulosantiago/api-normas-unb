"""Conferências feitas nos PDFs recebidos."""

import hashlib

from django.core.exceptions import ValidationError

TAMANHO_MAXIMO = 20 * 1024 * 1024  # 20 MB


def conferir_pdf(arquivo):
    """Recusa arquivo grande demais ou que não seja PDF de verdade."""
    if arquivo.size > TAMANHO_MAXIMO:
        raise ValidationError("O arquivo passa de 20 MB.")
    arquivo.seek(0)
    inicio = arquivo.read(5)
    arquivo.seek(0)
    if inicio != b"%PDF-":  # todo PDF começa assim, qualquer que seja o nome
        raise ValidationError("O arquivo não é um PDF.")


def calcular_hash(arquivo):
    """Impressão digital do arquivo: o mesmo PDF gera sempre o mesmo valor."""
    arquivo.seek(0)
    impressao = hashlib.sha256()
    for pedaco in arquivo.chunks():
        impressao.update(pedaco)
    arquivo.seek(0)
    return impressao.hexdigest()