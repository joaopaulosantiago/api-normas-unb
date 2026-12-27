"""Erros da API, todos no mesmo formato."""

import logging

from rest_framework.response import Response
from rest_framework.views import exception_handler, set_rollback

from .logs import id_requisicao

logger = logging.getLogger("api")

ERROS = {
    400: ("dados_invalidos", "Os dados enviados são inválidos."),
    401: ("nao_autenticado", "Login necessário, ou credencial inválida ou vencida."),
    403: ("sem_permissao", "Você não tem permissão para fazer isso."),
    404: ("nao_encontrado", "O que você procura não existe."),
    405: ("metodo_nao_permitido", "Este endereço não aceita esse método."),
    415: ("formato_nao_aceito", "Envie os dados em JSON."),
    429: ("limite_excedido", "Muitos pedidos. Tente de novo mais tarde."),
    500: ("erro_interno", "Erro na API. Informe o id_requisicao ao responsável."),
    503: ("ia_indisponivel", "O serviço de IA não respondeu. Tente de novo em instantes."),    
}


def tratar_erro(exc, context):
    """Devolve todos os erros da API no mesmo formato."""
    resposta = exception_handler(exc, context)
    if resposta is None:  # erro inesperado: detalhe só no log, nunca na resposta
        logger.error("erro inesperado", exc_info=exc)
        set_rollback()
        resposta = Response(status=500)
    elif resposta.status_code >= 500:
        logger.error("serviço indisponível", exc_info=exc)

    codigo, mensagem = ERROS.get(resposta.status_code, ("erro", "Não foi possível atender."))
    erro = {"codigo": codigo, "mensagem": mensagem, "id_requisicao": id_requisicao.get()}
    if resposta.status_code == 400:
        erro["campos"] = resposta.data  # diz qual campo está errado
    resposta.data = {"erro": erro}
    return resposta