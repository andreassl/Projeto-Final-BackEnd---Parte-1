from django.contrib import admin

from .models import Arranjo, Cliente, Encomenda, Flor


@admin.register(Arranjo)
class ArranjoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "nome", "tipo_flor", "flor", "ocasiao",
        "preco", "estoque", "disponivel", "criado_em",
    )
    list_filter = ("ocasiao", "disponivel", "flor")
    search_fields = ("nome", "tipo_flor")


@admin.register(Flor)
class FlorAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "cor", "preco_unitario", "ativa")
    list_filter = ("ativa", "cor")
    search_fields = ("nome", "cor")


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "cpf", "email", "telefone")
    list_filter = ("criado_em",)
    search_fields = ("nome", "cpf", "email")


@admin.register(Encomenda)
class EncomendaAdmin(admin.ModelAdmin):
    list_display = (
        "id", "codigo", "cliente", "arranjo",
        "quantidade", "data_entrega", "status",
    )
    list_filter = ("status", "data_entrega")
    search_fields = ("codigo", "cliente__nome", "arranjo__nome")