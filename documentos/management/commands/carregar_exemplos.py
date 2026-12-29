from datetime import date

from django.conf import settings
from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand

from documentos.arquivos import calcular_hash
from documentos.models import Documento, Unidade

PASTA = settings.BASE_DIR / "exemplos"

EXEMPLOS = [
    {
        "arquivo": "regulamento_atividades_complementares.pdf",
        "titulo": "Regulamento de Atividades Complementares - Engenharia Mecânica",
        "tipo": "regulamento",
        "unidade": "FT / ENM",
        "origem": "https://enm.unb.br/wp-content/uploads/2026/07/"
        "Regulamento_Atividade_Complementar.pdf",
    },
    {
        "arquivo": "calendario_academico_2027.pdf",
        "titulo": "Calendário Acadêmico da UnB para o ano letivo de 2027",
        "tipo": "calendario",
        "unidade": "CEPE",
        "numero": "0151",
        "ano": 2026,
        "validade": date(2028, 2, 22),
        "origem": "https://saa.unb.br/wp-content/uploads/2026/06/"
        "CEPE-0151-2026-Calendarios-2027.pdf",
    },
]


class Command(BaseCommand):
    help = "Cadastra os documentos de exemplo e gera os vetores."

    def handle(self, *args, **options):
        for exemplo in EXEMPLOS:
            dados = dict(exemplo)
            nome = dados.pop("arquivo")
            unidade = Unidade.objects.filter(sigla=dados.pop("unidade")).first()
            with open(PASTA / nome, "rb") as pdf:
                arquivo = File(pdf, name=nome)
                hash_arquivo = calcular_hash(arquivo)
                if Documento.objects.filter(hash=hash_arquivo).exists():
                    self.stdout.write(f"Já cadastrado: {dados['titulo']}")
                    continue
                Documento.objects.create(
                    **dados,
                    unidade=unidade,
                    status=Documento.Status.VIGENTE,
                    nivel_acesso=Documento.NivelAcesso.PUBLICO,
                    arquivo=arquivo,
                    hash=hash_arquivo,
                )
            self.stdout.write(f"Cadastrado: {dados['titulo']}")
        call_command("processar_documentos")