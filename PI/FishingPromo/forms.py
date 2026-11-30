from django.core.validators import URLValidator
from django.forms import ModelForm, URLField

from .models import Equipamento


class EquipamentoForm(ModelForm):
    imagem_url = URLField(
        label="Imagem do produto", required=False, max_length=2048,
        assume_scheme="https", validators=[URLValidator(schemes=["http", "https"])],
    )

    class Meta:
        model = Equipamento
        fields = ("nome_modelo", "marca", "tipo", "preco", "ano", "disponivel", "quantidade", "imagem_url")
