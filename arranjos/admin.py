from django.contrib import admin

from .models import Arranjo


@admin.register(Arranjo)
class ArranjoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "tipo_flor",
        "ocasiao",
        "preco",
        "estoque",
        "disponivel",
        "criado_em",
    )
    list_filter = ("ocasiao", "disponivel")
    search_fields = ("nome", "tipo_flor")