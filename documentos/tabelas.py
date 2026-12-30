"""Transforma os quadros do PDF em frases, para a IA não perder a relação entre linha e coluna."""

import pdfplumber

FOLGA = 2  # diferença, em pontos, aceita entre bordas que deveriam coincidir


def ler_celulas(quadro):
    """Devolve o texto de cada célula preenchida: {(x0, topo, x1, base): "texto"}."""
    textos = {}
    for linha, valores in zip(quadro.rows, quadro.extract(), strict=True):
        for celula, valor in zip(linha.cells, valores, strict=True):
            if celula and valor and valor.strip():
                textos[celula] = " ".join(valor.split())
    return textos


def separar_linhas(textos):
    """Agrupa as células por linha. A célula mesclada aparece em todas as linhas que ocupa."""
    bordas = sorted({borda for _, topo, _, base in textos for borda in (topo, base)})
    linhas = []
    for topo, base in zip(bordas, bordas[1:]):
        if base - topo <= FOLGA:
            continue
        meio = (topo + base) / 2
        linha = sorted(celula for celula in textos if celula[1] < meio < celula[3])
        if linha and linha not in linhas:
            linhas.append(linha)
    return linhas


def frases_do_quadro(quadro):
    """Uma frase por linha: "Grupo: 2; Atividades: mais de 40 horas; Pontuação: 60 pontos."."""
    textos = ler_celulas(quadro)
    linhas = separar_linhas(textos)
    if not linhas:
        return []

    def de_lado_a_lado(linha):
        largura = quadro.bbox[2] - quadro.bbox[0]
        return len(linha) == 1 and linha[0][2] - linha[0][0] >= largura - 2 * FOLGA

    # O cabeçalho vai até a base da célula mais alta da primeira linha.
    # Se a primeira linha é um título de lado a lado, o quadro não tem cabeçalho.
    cabecalho = []
    if not de_lado_a_lado(linhas[0]):
        fim = max(celula[3] for celula in linhas[0])
        cabecalho = [celula for celula in textos if celula[3] <= fim + FOLGA]

    frases, secao = [], ""
    for linha in linhas:
        if any(celula in cabecalho for celula in linha):
            continue
        if de_lado_a_lado(linha):
            secao = textos[linha[0]]
            continue
        if len(linha) < 2:  # campo vazio de formulário: não informa nada
            continue
        partes = {}  # nome da coluna -> valores
        for celula in linha:
            meio = (celula[0] + celula[2]) / 2
            acima = sorted((c for c in cabecalho if c[0] < meio < c[2]), key=lambda c: c[1])
            nome = " ".join(textos[c] for c in acima)
            partes.setdefault(nome, []).append(textos[celula])
        frase = "; ".join(
            f"{nome}: {', '.join(valores)}" if nome else ", ".join(valores)
            for nome, valores in partes.items()
        )
        frases.append(f"{secao}: {frase}." if secao else f"{frase}.")
    return frases


def extrair_frases(arquivo):
    """Devolve as frases dos quadros de cada página: {4: ["...", "..."]}."""
    paginas = {}
    with pdfplumber.open(arquivo) as pdf:
        for numero, pagina in enumerate(pdf.pages, start=1):
            frases = [f for quadro in pagina.find_tables() for f in frases_do_quadro(quadro)]
            if frases:
                paginas[numero] = frases
    return paginas
