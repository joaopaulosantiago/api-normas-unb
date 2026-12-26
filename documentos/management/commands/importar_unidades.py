import csv
from pathlib import Path

from django.core.management.base import BaseCommand

from documentos.models import Unidade

ARQUIVO = Path(__file__).resolve().parents[2] / "dados" / "unidades_sei.csv"


class Command(BaseCommand):
    help = "Importa as unidades do SEI a partir do CSV."

    def handle(self, *args, **options):
        novas = 0
        with open(ARQUIVO, encoding="utf-8", newline="") as arquivo:
            for linha in csv.DictReader(arquivo, delimiter=";"):
                # Se a sigla já existe, atualiza o nome; se não, cria.
                _, criada = Unidade.objects.update_or_create(
                    sigla=linha["sigla"], defaults={"nome": linha["nome"]}
                )
                novas += criada
        self.stdout.write(f"{novas} novas. Total: {Unidade.objects.count()} unidades.")