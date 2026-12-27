from django.core.management.base import BaseCommand
from django.db.models import F

from documentos.ingestao import processar
from documentos.models import Documento


class Command(BaseCommand):
    help = "Gera trechos e vetores dos PDFs novos ou trocados."

    def handle(self, *args, **options):
        pendentes = Documento.objects.exclude(arquivo="").exclude(hash_processado=F("hash"))
        if not pendentes:
            self.stdout.write("Nada para processar.")
        for documento in pendentes:
            try:
                total = processar(documento)
            except Exception as erro:  # um PDF com problema não para os outros
                self.stderr.write(f"FALHOU: {documento.titulo}: {erro}")
                continue
            aviso = "" if total else " (sem texto: deve ser um PDF escaneado)"
            self.stdout.write(f"{documento.titulo}: {total} trechos{aviso}")