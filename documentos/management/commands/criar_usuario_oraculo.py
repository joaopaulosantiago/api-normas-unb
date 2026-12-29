from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from decouple import config


class Command(BaseCommand):
    help = "Cria ou atualiza o usuário que o Oráculo usa: lê e pergunta, mas não altera nada."

    def handle(self, *args, **options):
        nome = config("ORACULO_USUARIO", default="oraculo")
        senha = config("ORACULO_SENHA", default="")
        if not senha:
            raise CommandError("Defina ORACULO_SENHA nas variáveis de ambiente.")

        usuario, criado = User.objects.get_or_create(username=nome)
        if usuario.is_staff or usuario.is_superuser:  # nunca troca a senha de um administrador
            raise CommandError(f"'{nome}' é administrador. Escolha outro nome para o Oráculo.")
        if not usuario.check_password(senha):
            usuario.set_password(senha)
            usuario.save()
        self.stdout.write(f"Usuário '{nome}' {'criado' if criado else 'conferido'}.")
