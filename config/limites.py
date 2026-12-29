"""Limite de pedidos por minuto, para ninguém sobrecarregar a API nem a IA."""

from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle, UserRateThrottle


class EnderecoReal:
    """Conta os pedidos pelo endereço de quem pediu, e não pelo do Cloudflare."""

    def get_ident(self, request):
        return request.META.get("HTTP_CF_CONNECTING_IP") or super().get_ident(request)


class LimiteVisitante(EnderecoReal, AnonRateThrottle):
    """Quem não fez login."""


class LimiteLogin(EnderecoReal, AnonRateThrottle):
    """Tentativas de login. Dificulta a adivinhação de senhas."""

    scope = "login"


class LimiteUsuario(EnderecoReal, UserRateThrottle):
    """Quem fez login."""


class LimitePorRota(EnderecoReal, ScopedRateThrottle):
    """Limite próprio de uma rota, definido em `throttle_scope`."""
