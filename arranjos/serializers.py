from rest_framework import serializers

from .models import Arranjo, Cliente, Encomenda, Flor


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "cpf", "email", "telefone", "criado_em"]
        read_only_fields = ["id", "criado_em"]

    def validate_cpf(self, value):
        if not (value.isdigit() and len(value) == 11):
            raise serializers.ValidationError("O CPF deve ter 11 dígitos numéricos.")
        return value


class FlorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flor
        fields = ["id", "nome", "cor", "preco_unitario", "ativa"]
        read_only_fields = ["id"]

    def validate_preco_unitario(self, value):
        if value <= 0:
            raise serializers.ValidationError("O preço unitário deve ser maior que zero.")
        return value


class ArranjoSerializer(serializers.ModelSerializer):
    # A flor é opcional (o model aceita null), mas um id inexistente devolve 400.
    flor = serializers.PrimaryKeyRelatedField(
        queryset=Flor.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "A flor informada não existe.",
            "incorrect_type": "Informe o id numérico da flor.",
        },
    )

    class Meta:
        model = Arranjo
        fields = ["id", "nome", "tipo_flor", "ocasiao", "preco",
                  "estoque", "disponivel", "criado_em", "flor"]
        read_only_fields = ["id", "criado_em"]

    def validate_preco(self, value):
        if value <= 0:
            raise serializers.ValidationError("O preço deve ser maior que zero.")
        return value

    def validate_estoque(self, value):
        if value < 0:
            raise serializers.ValidationError("O estoque não pode ser negativo.")
        return value


class EncomendaSerializer(serializers.ModelSerializer):
    cliente = serializers.PrimaryKeyRelatedField(
        queryset=Cliente.objects.all(),
        error_messages={
            "does_not_exist": "O cliente informado não existe.",
            "incorrect_type": "Informe o id numérico do cliente.",
            "required": "O cliente é obrigatório.",
            "null": "O cliente é obrigatório.",
        },
    )
    arranjo = serializers.PrimaryKeyRelatedField(
        queryset=Arranjo.objects.all(),
        error_messages={
            "does_not_exist": "O arranjo informado não existe.",
            "incorrect_type": "Informe o id numérico do arranjo.",
            "required": "O arranjo é obrigatório.",
            "null": "O arranjo é obrigatório.",
        },
    )
    # Calculado na leitura (preço do arranjo x quantidade); não é coluna do banco.
    valor_total = serializers.SerializerMethodField()

    class Meta:
        model = Encomenda
        fields = ["id", "codigo", "cliente", "arranjo", "quantidade",
                  "data_entrega", "endereco_entrega", "status",
                  "valor_total", "criado_em"]
        read_only_fields = ["id", "valor_total", "criado_em"]

    def get_valor_total(self, obj):
        return str(obj.arranjo.preco * obj.quantidade)

    def validate_quantidade(self, value):
        if value <= 0:
            raise serializers.ValidationError("A quantidade deve ser maior que zero.")
        return value