"""Transforma o PDF em conhecimento: PDF -> texto -> trechos -> vetores."""

from django.conf import settings
from django.db import transaction
from openai import OpenAI
from pypdf import PdfReader

from .models import Documento, Trecho

TAMANHO = 1000  # letras por trecho
SOBRA = 150  # pedaço repetido entre um trecho e o próximo, para não cortar a ideia
LOTE = 32  # trechos enviados por vez ao modelo


def extrair_paginas(arquivo):
    """Devolve o texto de cada página: [(1, "..."), (2, "...")]."""
    paginas = []
    for numero, pagina in enumerate(PdfReader(arquivo).pages, start=1):
        texto = " ".join((pagina.extract_text() or "").replace("\x00", "").split())
        if texto:
            paginas.append((numero, texto))
    return paginas


def cortar(texto):
    """Corta o texto em trechos, sem partir palavras."""
    trechos = []
    inicio = 0
    while inicio < len(texto):
        fim = inicio + TAMANHO
        if fim < len(texto):
            fim = texto.rfind(" ", inicio + SOBRA, fim) if " " in texto[inicio + SOBRA : fim] else fim
        trechos.append(texto[inicio:fim].strip())
        if fim >= len(texto):
            break
        recuo = texto.find(" ", fim - SOBRA)
        inicio = recuo + 1 if 0 <= recuo < fim else fim
    return trechos


def gerar_vetores(textos):
    """Pede ao modelo um vetor (lista de números) para cada texto."""
    cliente = OpenAI(
        base_url=settings.EMBEDDING_BASE_URL, api_key=settings.EMBEDDING_API_KEY, timeout=120
    )
    vetores = []
    for i in range(0, len(textos), LOTE):
        resposta = cliente.embeddings.create(
            model=settings.EMBEDDING_MODEL, input=textos[i : i + LOTE], encoding_format="float"
        )
        vetores.extend(item.embedding for item in resposta.data)
    return vetores


def processar(documento):
    """Processa o PDF de um documento e devolve quantos trechos gravou."""
    with documento.arquivo.open("rb") as arquivo:
        partes = [
            (pagina, trecho)
            for pagina, texto in extrair_paginas(arquivo)
            for trecho in cortar(texto)
        ]
    vetores = gerar_vetores([texto for _, texto in partes])

    with transaction.atomic():  # ou grava tudo, ou não grava nada
        # Trava a ficha: se dois processos lerem o mesmo PDF, um espera o outro
        Documento.objects.select_for_update().get(pk=documento.pk)
        documento.trechos.all().delete()
        Trecho.objects.bulk_create(
            Trecho(documento=documento, pagina=pagina, ordem=ordem, texto=texto, vetor=vetor)
            for ordem, ((pagina, texto), vetor) in enumerate(zip(partes, vetores, strict=True))
        )
        documento.hash_processado = documento.hash
        documento.save(update_fields=["hash_processado"])
    return len(partes)
