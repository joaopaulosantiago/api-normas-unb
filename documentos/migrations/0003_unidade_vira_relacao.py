import django.db.models.deletion
from django.db import migrations, models


def ligar_unidades(apps, schema_editor):
    """Acha a unidade certa ignorando espaços: "FT/ENM" vira "FT / ENM"."""
    Documento = apps.get_model("documentos", "Documento")
    Unidade = apps.get_model("documentos", "Unidade")
    por_sigla = {u.sigla.replace(" ", ""): u for u in Unidade.objects.all()}
    for documento in Documento.objects.exclude(unidade_texto=""):
        documento.unidade = por_sigla.get(documento.unidade_texto.replace(" ", ""))
        documento.save()
        print(f"\n  {documento.unidade_texto} -> {documento.unidade and documento.unidade.sigla}")


class Migration(migrations.Migration):

    dependencies = [
        ('documentos', '0002_unidade'),
    ]

    operations = [
        # 1. guarda o texto antigo com outro nome
        migrations.RenameField("documento", "unidade", "unidade_texto"),
        # 2. cria o campo novo, que aponta para a tabela Unidade
        migrations.AddField(
            "documento",
            "unidade",
            models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="documentos",
                to="documentos.unidade",
                verbose_name="unidade",
            ),
        ),
        # 3. liga cada documento à sua unidade
        migrations.RunPython(ligar_unidades, migrations.RunPython.noop),
        # 4. apaga o texto antigo
        migrations.RemoveField("documento", "unidade_texto"),
    ]