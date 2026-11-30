from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Equipamento(models.Model):
    nome_modelo = models.CharField("nome e modelo", max_length=160)
    marca = models.CharField(max_length=100)
    tipo = models.CharField(max_length=80, blank=True)
    preco = models.DecimalField(
        "preço", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    ano = models.PositiveSmallIntegerField(blank=True, null=True, validators=[MinValueValidator(1)])
    disponivel = models.BooleanField("disponível em estoque", default=False)
    quantidade = models.PositiveIntegerField(default=0)
    imagem_url = models.URLField("Imagem do produto", max_length=2048, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.nome_modelo
