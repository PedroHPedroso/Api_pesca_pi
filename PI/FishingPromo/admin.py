from django.contrib import admin

from .models import Equipamento


@admin.register(Equipamento)
class EquipamentoAdmin(admin.ModelAdmin):
    list_display = ("nome_modelo", "marca", "tipo", "preco", "disponivel", "quantidade")
    list_filter = ("disponivel", "tipo")
    search_fields = ("nome_modelo", "marca")
