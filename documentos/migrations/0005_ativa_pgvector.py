from django.db import migrations
from pgvector.django import VectorExtension

class Migration(migrations.Migration):

    dependencies = [
        ('documentos', '0004_arquivo_e_hash'),
    ]

    operations = [
        VectorExtension(),
    ]
