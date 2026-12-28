"""Testes da API. Rode com: python manage.py test

A IA é simulada: os testes não dependem do Ollama nem gastam tempo com ele.
"""

import logging
from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from openai import OpenAIError
from rest_framework.test import APITestCase

from .ingestao import TAMANHO, cortar
from .models import Documento, Trecho

DOCUMENTOS = "/v1/documentos/"
BUSCAR = "/v1/normas/buscar/"
PERGUNTAR = "/v1/normas/perguntar/"

# Vetores de mentira: um aponta para "horas", o outro para "datas"
VETOR_HORAS = [1.0] + [0.0] * 1023
VETOR_DATAS = [0.0, 1.0] + [0.0] * 1022


class BaseTeste(APITestCase):
    """Prepara os dados usados por todos os testes."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser("admin", password="senha-de-teste")
        cls.leitor = User.objects.create_user("leitor", password="senha-de-teste")
        cls.regulamento = cls.criar("Regulamento", VETOR_HORAS)
        cls.calendario = cls.criar("Calendário", VETOR_DATAS, tipo="outro")

    @staticmethod
    def criar(titulo, vetor, **campos):
        dados = {"tipo": "manual", "status": "vigente", "nivel_acesso": "publico", **campos}
        documento = Documento.objects.create(titulo=titulo, **dados)
        Trecho.objects.create(
            documento=documento, pagina=1, ordem=0, texto=f"Texto de {titulo}", vetor=vetor
        )
        return documento

    def setUp(self):
        logging.disable(logging.CRITICAL)  # não suja o log com erros provocados
        self.addCleanup(logging.disable, logging.NOTSET)


class AcessoTeste(BaseTeste):
    """Quem pode ver e quem pode alterar."""

    def test_visitante_le_mas_nao_ve_pendente_nem_fora_da_base(self):
        self.criar("Pendente", VETOR_HORAS, status="pendente")
        self.criar("Sigiloso", VETOR_HORAS, nivel_acesso="fora")
        resposta = self.client.get(DOCUMENTOS)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 2)

    def test_visitante_nao_cadastra(self):
        resposta = self.client.post(DOCUMENTOS, {"titulo": "X", "tipo": "manual"})
        self.assertEqual(resposta.status_code, 401)

    def test_usuario_sem_permissao_nao_cadastra(self):
        self.client.force_authenticate(self.leitor)
        resposta = self.client.post(DOCUMENTOS, {"titulo": "X", "tipo": "manual"})
        self.assertEqual(resposta.status_code, 403)

    def test_login_com_token_permite_cadastrar(self):
        login = {"username": "admin", "password": "senha-de-teste"}
        token = self.client.post("/v1/token/", login).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        resposta = self.client.post(DOCUMENTOS, {"titulo": "X", "tipo": "manual"})
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["status"], "pendente")


class ValidacaoTeste(BaseTeste):
    """Dados errados devolvem erro claro, sempre no mesmo formato."""

    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.admin)

    def test_sem_titulo(self):
        resposta = self.client.post(DOCUMENTOS, {"tipo": "manual"})
        self.assertEqual(resposta.status_code, 400)
        erro = resposta.json()["erro"]
        self.assertEqual(erro["codigo"], "dados_invalidos")
        self.assertIn("titulo", erro["campos"])
        self.assertEqual(erro["id_requisicao"], resposta["X-Request-ID"])

    def test_documento_que_nao_existe(self):
        self.assertEqual(self.client.get(f"{DOCUMENTOS}999999/").status_code, 404)

    def test_arquivo_que_nao_e_pdf(self):
        arquivo = SimpleUploadedFile("falso.pdf", b"isto nao e um pdf")
        dados = {"titulo": "X", "tipo": "manual", "arquivo": arquivo}
        resposta = self.client.post(DOCUMENTOS, dados, format="multipart")
        self.assertEqual(resposta.status_code, 400)

    def test_filtro_por_tipo(self):
        resposta = self.client.get(DOCUMENTOS, {"tipo": "manual"})
        self.assertEqual([d["titulo"] for d in resposta.json()["results"]], ["Regulamento"])


class IATeste(BaseTeste):
    """Os dois serviços de IA."""

    def test_busca_traz_o_mais_proximo_primeiro(self):
        with patch("documentos.busca.gerar_vetores", return_value=[VETOR_DATAS]):
            resposta = self.client.get(BUSCAR, {"q": "quando começam as aulas"})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["resultados"][0]["titulo"], "Calendário")

    def test_busca_ignora_documento_vencido(self):
        Documento.objects.filter(pk=self.calendario.pk).update(validade=date(2020, 1, 1))
        with patch("documentos.busca.gerar_vetores", return_value=[VETOR_DATAS]):
            resposta = self.client.get(BUSCAR, {"q": "aulas"})
        titulos = [r["titulo"] for r in resposta.json()["resultados"]]
        self.assertEqual(titulos, ["Regulamento"])

    def test_busca_sem_pergunta(self):
        self.assertEqual(self.client.get(BUSCAR).status_code, 400)

    def test_ia_fora_do_ar(self):
        with patch("documentos.busca.gerar_vetores", side_effect=OpenAIError("caiu")):
            resposta = self.client.get(BUSCAR, {"q": "aulas"})
        self.assertEqual(resposta.status_code, 503)

    def test_perguntar_exige_login(self):
        resposta = self.client.post(PERGUNTAR, {"question": "Quantas horas?"})
        self.assertEqual(resposta.status_code, 401)

    def test_perguntar_responde_com_fontes(self):
        self.client.force_authenticate(self.leitor)
        with (
            patch("documentos.busca.gerar_vetores", return_value=[VETOR_HORAS]),
            patch("documentos.resposta.perguntar_ao_modelo", return_value="São 12 créditos."),
        ):
            resposta = self.client.post(PERGUNTAR, {"question": "Quantos créditos?"})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["answer"], "São 12 créditos.")
        self.assertEqual(resposta.json()["sources"][0]["title"], "Regulamento")

    def test_perguntar_sem_resposta_nao_mostra_fontes(self):
        self.client.force_authenticate(self.leitor)
        nao_achou = "Não encontrei essa informação na base."
        with (
            patch("documentos.busca.gerar_vetores", return_value=[VETOR_HORAS]),
            patch("documentos.resposta.perguntar_ao_modelo", return_value=nao_achou),
        ):
            resposta = self.client.post(PERGUNTAR, {"question": "Receita de bolo?"})
        self.assertEqual(resposta.json(), {"answer": nao_achou, "sources": []})


class CorteTeste(BaseTeste):
    """O texto é cortado sem perder nada."""

    def test_trechos_respeitam_o_tamanho_e_nao_perdem_palavras(self):
        palavras = [f"palavra{n}" for n in range(1000)]
        trechos = cortar(" ".join(palavras))
        self.assertTrue(all(len(trecho) <= TAMANHO for trecho in trechos))
        encontradas = {palavra for trecho in trechos for palavra in trecho.split()}
        self.assertEqual(encontradas, set(palavras))