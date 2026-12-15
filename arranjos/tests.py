from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Arranjo, Flor


def extrair_itens_listagem(dados):
    """Compatibiliza a asserção da listagem caso PageNumberPagination seja ativada na main."""
    if isinstance(dados, dict) and "results" in dados:
        return dados["results"]
    return dados


class ArranjoCRUDTests(APITestCase):
    def setUp(self):
        self.url_lista = "/api/arranjos/"
        self.url_resumo = "/api/arranjos/resumo/"
        self.flor_rosa = Flor.objects.create(
            nome="Rosa Vermelha",
            cor="Vermelha",
            preco_unitario=Decimal("12.50"),
            ativa=True,
        )
        self.flor_orquidea = Flor.objects.create(
            nome="Orquidea Branca",
            cor="Branca",
            preco_unitario=Decimal("38.00"),
            ativa=True,
        )
        self.arranjo = Arranjo.objects.create(
            nome="Buque de Rosas Vermelhas",
            tipo_flor="Rosa",
            ocasiao="aniversario",
            preco=Decimal("149.90"),
            estoque=5,
            disponivel=True,
            flor=self.flor_rosa,
        )
        self.url_detalhe = f"/api/arranjos/{self.arranjo.id}/"

    def test_listar_arranjos_retorna_200(self):
        response = self.client.get(self.url_lista)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(response.data)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["nome"], "Buque de Rosas Vermelhas")
        self.assertEqual(itens[0]["flor"], self.flor_rosa.id)

    def test_criar_arranjo_valido_retorna_201(self):
        payload = {
            "nome": "Arranjo de Orquideas Brancas",
            "tipo_flor": "Orquidea",
            "ocasiao": "casamento",
            "preco": "289.50",
            "estoque": 3,
            "disponivel": True,
            "flor": self.flor_orquidea.id,
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Arranjo.objects.count(), 2)
        self.assertIn("id", response.data)
        self.assertIn("criado_em", response.data)
        self.assertEqual(response.data["nome"], payload["nome"])
        self.assertEqual(response.data["preco"], "289.50")
        self.assertEqual(response.data["flor"], self.flor_orquidea.id)

    def test_criar_arranjo_preco_zero_e_estoque_negativo_retorna_400(self):
        payload = {
            "nome": "Arranjo Invalido",
            "tipo_flor": "Girassol",
            "ocasiao": "outro",
            "preco": "0.00",
            "estoque": -3,
            "flor": self.flor_rosa.id,
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("preco", response.data)
        self.assertIn("estoque", response.data)
        self.assertIn("O preço deve ser maior que zero.", str(response.data["preco"][0]))
        self.assertIn("O estoque não pode ser negativo.", str(response.data["estoque"][0]))

    def test_criar_arranjo_campos_obrigatorios_ausentes_retorna_400(self):
        response = self.client.post(self.url_lista, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ("nome", "tipo_flor", "ocasiao", "preco"):
            self.assertIn(campo, response.data)

    def test_detalhar_arranjo_existente_retorna_200_e_inexistente_404(self):
        response_ok = self.client.get(self.url_detalhe)
        self.assertEqual(response_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(response_ok.data["id"], self.arranjo.id)
        self.assertEqual(response_ok.data["tipo_flor"], "Rosa")
        self.assertEqual(response_ok.data["flor"], self.flor_rosa.id)

        response_404 = self.client.get("/api/arranjos/9999/")
        self.assertEqual(response_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_substituir_arranjo_put_retorna_200_400_e_404(self):
        payload_completo = {
            "nome": "Buque de Rosas Colombianas",
            "tipo_flor": "Rosa Colombiana",
            "ocasiao": "casamento",
            "preco": "199.90",
            "estoque": 4,
            "disponivel": True,
            "flor": self.flor_orquidea.id,
        }
        response_ok = self.client.put(self.url_detalhe, payload_completo, format="json")
        self.assertEqual(response_ok.status_code, status.HTTP_200_OK)
        self.arranjo.refresh_from_db()
        self.assertEqual(self.arranjo.nome, "Buque de Rosas Colombianas")
        self.assertEqual(self.arranjo.ocasiao, "casamento")
        self.assertEqual(self.arranjo.preco, Decimal("199.90"))
        self.assertEqual(self.arranjo.flor_id, self.flor_orquidea.id)

        response_400 = self.client.put(self.url_detalhe, {"nome": "Apenas Nome"}, format="json")
        self.assertEqual(response_400.status_code, status.HTTP_400_BAD_REQUEST)

        response_404 = self.client.put("/api/arranjos/9999/", payload_completo, format="json")
        self.assertEqual(response_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_atualizar_parcial_patch_retorna_200_400_e_404(self):
        response_ok = self.client.patch(
            self.url_detalhe, {"preco": "169.90"}, format="json"
        )
        self.assertEqual(response_ok.status_code, status.HTTP_200_OK)
        self.arranjo.refresh_from_db()
        self.assertEqual(self.arranjo.preco, Decimal("169.90"))
        self.assertEqual(self.arranjo.nome, "Buque de Rosas Vermelhas")
        self.assertEqual(self.arranjo.flor_id, self.flor_rosa.id)

        response_400 = self.client.patch(
            self.url_detalhe, {"preco": "-10.00"}, format="json"
        )
        self.assertEqual(response_400.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("O preço deve ser maior que zero.", str(response_400.data["preco"][0]))

        response_404 = self.client.patch(
            "/api/arranjos/9999/", {"preco": "120.00"}, format="json"
        )
        self.assertEqual(response_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_remover_arranjo_delete_retorna_204_e_404(self):
        response_204 = self.client.delete(self.url_detalhe)
        self.assertEqual(response_204.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Arranjo.objects.filter(id=self.arranjo.id).exists())

        response_404 = self.client.delete("/api/arranjos/9999/")
        self.assertEqual(response_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_metodo_nao_permitido_retorna_405(self):
        response_post = self.client.post(self.url_resumo, {}, format="json")
        self.assertEqual(response_post.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        response_delete = self.client.delete(self.url_resumo)
        self.assertEqual(response_delete.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class ArranjoFiltrosEResumoTests(APITestCase):
    def setUp(self):
        self.url_lista = "/api/arranjos/"
        self.url_resumo = "/api/arranjos/resumo/"
        self.flor_orquidea = Flor.objects.create(
            nome="Orquidea Phalaenopsis",
            cor="Branca",
            preco_unitario=Decimal("42.00"),
            ativa=True,
        )
        self.flor_girassol = Flor.objects.create(
            nome="Girassol Amarelo",
            cor="Amarela",
            preco_unitario=Decimal("15.00"),
            ativa=True,
        )
        self.a1 = Arranjo.objects.create(
            nome="Arranjo Noiva Classico",
            tipo_flor="Orquidea",
            ocasiao="casamento",
            preco=Decimal("320.00"),
            estoque=4,
            disponivel=True,
            flor=self.flor_orquidea,
        )
        self.a2 = Arranjo.objects.create(
            nome="Centro de Mesa Casamento",
            tipo_flor="Lirio",
            ocasiao="casamento",
            preco=Decimal("210.00"),
            estoque=0,
            disponivel=False,
            flor=None,
        )
        self.a3 = Arranjo.objects.create(
            nome="Buque Feliz Aniversario",
            tipo_flor="Girassol",
            ocasiao="aniversario",
            preco=Decimal("130.00"),
            estoque=6,
            disponivel=True,
            flor=self.flor_girassol,
        )

    def test_filtrar_por_ocasiao(self):
        response = self.client.get(f"{self.url_lista}?ocasiao=casamento")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(response.data)
        self.assertEqual(len(itens), 2)
        self.assertTrue(all(item["ocasiao"] == "casamento" for item in itens))

    def test_filtrar_por_disponivel_true(self):
        response = self.client.get(f"{self.url_lista}?disponivel=true")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(response.data)
        self.assertEqual(len(itens), 2)
        self.assertTrue(all(item["disponivel"] is True for item in itens))

    def test_filtrar_por_disponivel_false(self):
        response = self.client.get(f"{self.url_lista}?disponivel=false")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(response.data)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["id"], self.a2.id)
        self.assertFalse(itens[0]["disponivel"])

    def test_filtrar_combinado_ocasiao_e_disponivel(self):
        response = self.client.get(
            f"{self.url_lista}?ocasiao=casamento&disponivel=true"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(response.data)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["id"], self.a1.id)

    def test_resumo_retorna_totais_corretos(self):
        response = self.client.get(self.url_resumo)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "total_arranjos": 3,
                "disponiveis": 2,
                "indisponiveis": 1,
                "estoque_total": 10,
            },
        )

    def test_resumo_com_banco_vazio_retorna_zeros(self):
        Arranjo.objects.all().delete()
        response = self.client.get(self.url_resumo)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "total_arranjos": 0,
                "disponiveis": 0,
                "indisponiveis": 0,
                "estoque_total": 0,
            },
        )


class ArranjoEncomendarTests(APITestCase):
    def setUp(self):
        self.flor_tulipa = Flor.objects.create(
            nome="Tulipa Holandesa",
            cor="Vermelha",
            preco_unitario=Decimal("18.00"),
            ativa=True,
        )

    def test_encomendar_baixa_normal_mantem_disponivel_true(self):
        arranjo = Arranjo.objects.create(
            nome="Buque de Tulipas",
            tipo_flor="Tulipa",
            ocasiao="aniversario",
            preco=Decimal("180.00"),
            estoque=3,
            disponivel=True,
            flor=self.flor_tulipa,
        )
        response = self.client.post(f"/api/arranjos/{arranjo.id}/encomendar/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["estoque"], 2)
        self.assertTrue(response.data["disponivel"])
        self.assertEqual(response.data["flor"], self.flor_tulipa.id)

        arranjo.refresh_from_db()
        self.assertEqual(arranjo.estoque, 2)
        self.assertTrue(arranjo.disponivel)

    def test_encomendar_ultima_unidade_zera_estoque_e_vira_disponivel_false(self):
        arranjo = Arranjo.objects.create(
            nome="Arranjo Especial Casamento",
            tipo_flor="Orquidea",
            ocasiao="casamento",
            preco=Decimal("290.00"),
            estoque=1,
            disponivel=True,
            flor=self.flor_tulipa,
        )
        response = self.client.post(f"/api/arranjos/{arranjo.id}/encomendar/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["estoque"], 0)
        self.assertFalse(response.data["disponivel"])
        self.assertEqual(response.data["flor"], self.flor_tulipa.id)

        arranjo.refresh_from_db()
        self.assertEqual(arranjo.estoque, 0)
        self.assertFalse(arranjo.disponivel)

    def test_encomendar_sem_estoque_retorna_409_conflict(self):
        arranjo = Arranjo.objects.create(
            nome="Coroa de Flores",
            tipo_flor="Crisantemo",
            ocasiao="luto",
            preco=Decimal("350.00"),
            estoque=0,
            disponivel=False,
            flor=None,
        )
        response = self.client.post(f"/api/arranjos/{arranjo.id}/encomendar/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            response.data,
            {"erro": "Arranjo sem estoque disponível para encomenda."},
        )

        arranjo.refresh_from_db()
        self.assertEqual(arranjo.estoque, 0)
        self.assertFalse(arranjo.disponivel)
