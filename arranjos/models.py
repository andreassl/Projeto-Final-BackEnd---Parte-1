from django.db import models

OCASIAO_CHOICES = [
    ("aniversario", "Aniversário"),
    ("casamento", "Casamento"),
    ("luto", "Luto"),
    ("outro", "Outro"),
]

STATUS_ENCOMENDA_CHOICES = [
    ("pendente", "Pendente"),
    ("entregue", "Entregue"),
    ("cancelada", "Cancelada"),
]


class Arranjo(models.Model):
    nome = models.CharField(max_length=120)
    tipo_flor = models.CharField(max_length=80)
    ocasiao = models.CharField(max_length=20, choices=OCASIAO_CHOICES)
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    estoque = models.IntegerField(default=0)
    disponivel = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    flor = models.ForeignKey(
        "Flor",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="arranjos",
    )

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Arranjo"
        verbose_name_plural = "Arranjos"

    def __str__(self):
        return f"{self.nome} ({self.get_ocasiao_display()})"


class Flor(models.Model):
    nome = models.CharField(max_length=80, unique=True)
    cor = models.CharField(max_length=40)
    preco_unitario = models.DecimalField(max_digits=8, decimal_places=2)
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Flor"
        verbose_name_plural = "Flores"

    def __str__(self):
        return f"{self.nome} ({self.cor})"


class Cliente(models.Model):
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=11, unique=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.nome


class Encomenda(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="encomendas",
    )
    arranjo = models.ForeignKey(
        Arranjo,
        on_delete=models.PROTECT,
        related_name="encomendas",
    )
    quantidade = models.PositiveIntegerField(default=1)
    data_entrega = models.DateField()
    endereco_entrega = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20,
        choices=STATUS_ENCOMENDA_CHOICES,
        default="pendente",
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Encomenda"
        verbose_name_plural = "Encomendas"

    def __str__(self):
        return f"{self.codigo} - {self.cliente.nome}"