import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.db.models import F

from documentos.ingestao import VERSAO, processar
from documentos.models import Documento


class Command(BaseCommand):
    help = "Gera trechos e vetores dos PDFs novos, trocados ou lidos por uma versão antiga."

    def add_arguments(self, parser):
        parser.add_argument(
            "--continuo", action="store_true", help="fica ligado e procura PDFs novos sozinho"
        )
        parser.add_argument(
            "--intervalo", type=int, default=30, help="segundos entre uma procura e outra"
        )

    def handle(self, *args, **options):
        if not options["continuo"]:
            if not self.processar_pendentes():
                self.stdout.write("Nada para processar.")
            return

        self.stdout.write("Processador ligado: aguardando PDFs novos.")
        while True:
            close_old_connections()  # reabre a conexão se o banco tiver reiniciado
            try:
                self.processar_pendentes()
            except Exception as erro:  # banco fora do ar: tenta de novo na próxima volta
                self.stderr.write(f"FALHOU: {erro}")
            time.sleep(options["intervalo"])

    def processar_pendentes(self):
        """Processa cada PDF novo ou trocado e devolve quantos encontrou."""
        pendentes = Documento.objects.exclude(arquivo="").exclude(
            hash_processado=F("hash"), versao_leitura=VERSAO
        )
        for documento in pendentes:
            try:
                total = processar(documento)
            except Exception as erro:  # um PDF com problema não para os outros
                self.stderr.write(f"FALHOU: {documento.titulo}: {erro}")
                continue
            aviso = "" if total else " (sem texto: deve ser um PDF escaneado)"
            self.stdout.write(f"{documento.titulo}: {total} trechos{aviso}")
        return len(pendentes)
