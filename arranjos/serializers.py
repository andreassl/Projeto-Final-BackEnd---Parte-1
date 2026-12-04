from rest_framework import serializers

from .models import Arranjo


class ArranjoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Arranjo
        fields = ["id", "nome", "tipo_flor", "ocasiao", "preco",
                  "estoque", "disponivel", "criado_em"]
        read_only_fields = ["id", "criado_em"]

    def validate_preco(self, value):
        if value <= 0:
            raise serializers.ValidationError("O preço deve ser maior que zero.")
        return value

    def validate_estoque(self, value):
        if value < 0:
            raise serializers.ValidationError("O estoque não pode ser negativo.")
        return value