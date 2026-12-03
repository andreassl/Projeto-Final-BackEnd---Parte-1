from django.db import models

OCASIAO_CHOICES = [
    ("aniversario", "Aniversário"),
    ("casamento", "Casamento"),
    ("luto", "Luto"),
    ("outro", "Outro"),
]


class Arranjo(models.Model):
    nome = models.CharField(max_length=120)
    tipo_flor = models.CharField(max_length=80)
    ocasiao = models.CharField(max_length=20, choices=OCASIAO_CHOICES)
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    estoque = models.IntegerField(default=0)
    disponivel = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "Arranjo"
        verbose_name_plural = "Arranjos"

    def __str__(self):
        return f"{self.nome} ({self.get_ocasiao_display()})"