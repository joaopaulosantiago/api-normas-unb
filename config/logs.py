"""Logs da API: uma linha JSON por pedido."""

import json
import logging
import time
import uuid
from contextvars import ContextVar

logger = logging.getLogger("api")

# Número do pedido em andamento. Aparece no log e na resposta.
id_requisicao = ContextVar("id_requisicao", default="-")


class FormatadorJson(logging.Formatter):
    """Escreve cada registro como uma linha JSON."""

    def format(self, record):
        dados = {
            "momento": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "nivel": record.levelname,
            "mensagem": record.getMessage(),
            "id_requisicao": id_requisicao.get(),
            **getattr(record, "dados", {}),
        }
        if record.exc_info:
            dados["excecao"] = self.formatException(record.exc_info)
        return json.dumps(dados, ensure_ascii=False)


class LogRequisicaoMiddleware:
    """Registra todo pedido: quem, o quê, resultado e duração.

    Não registra corpo, cabeçalhos nem parâmetros: ali podem vir senha e token.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        id_requisicao.set(uuid.uuid4().hex)
        inicio = time.perf_counter()
        resposta = self.get_response(request)
        resposta["X-Request-ID"] = id_requisicao.get()

        if resposta.status_code >= 500:
            nivel = logging.ERROR
        elif resposta.status_code >= 400:
            nivel = logging.WARNING
        else:
            nivel = logging.INFO

        usuario = getattr(request, "user", None)
        logger.log(
            nivel,
            "requisicao",
            extra={
                "dados": {
                    "metodo": request.method,
                    "caminho": request.path,
                    "status": resposta.status_code,
                    "duracao_ms": round((time.perf_counter() - inicio) * 1000),
                    "usuario_id": usuario.pk if usuario else None,
                }
            },
        )
        return resposta