from datetime import date
from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Arranjo, Cliente, Encomenda, Flor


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


class FlorCRUDTests(APITestCase):
    def setUp(self):
        self.url_lista = "/api/flores/"
        self.flor = Flor.objects.create(
            nome="Rosa Colombiana",
            cor="Vermelha",
            preco_unitario=Decimal("12.50"),
            ativa=True,
        )
        self.url_detalhe = f"/api/flores/{self.flor.id}/"

    def test_listar_e_detalhar_flor_retorna_200_e_404(self):
        resp_lista = self.client.get(self.url_lista)
        self.assertEqual(resp_lista.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(resp_lista.data)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["nome"], "Rosa Colombiana")

        resp_detalhe = self.client.get(self.url_detalhe)
        self.assertEqual(resp_detalhe.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_detalhe.data["cor"], "Vermelha")

        resp_404 = self.client.get("/api/flores/9999/")
        self.assertEqual(resp_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_criar_flor_valida_201_invalida_400_e_nome_unique_400(self):
        resp_201 = self.client.post(
            self.url_lista,
            {"nome": "Lirio Branco", "cor": "Branca", "preco_unitario": "22.00", "ativa": True},
            format="json",
        )
        self.assertEqual(resp_201.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Flor.objects.count(), 2)

        resp_preco_inv = self.client.post(
            self.url_lista,
            {"nome": "Margarida", "cor": "Amarela", "preco_unitario": "0.00"},
            format="json",
        )
        self.assertEqual(resp_preco_inv.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn(
            "O preço unitário deve ser maior que zero.",
            str(resp_preco_inv.data["preco_unitario"][0]),
        )

        resp_duplicada = self.client.post(
            self.url_lista,
            {"nome": "Rosa Colombiana", "cor": "Branca", "preco_unitario": "15.00"},
            format="json",
        )
        self.assertEqual(resp_duplicada.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nome", resp_duplicada.data)

    def test_put_patch_delete_e_405_em_flor(self):
        payload_put = {
            "nome": "Rosa Colombiana Especial",
            "cor": "Vinho",
            "preco_unitario": "16.00",
            "ativa": False,
        }
        resp_put = self.client.put(self.url_detalhe, payload_put, format="json")
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.flor.refresh_from_db()
        self.assertEqual(self.flor.cor, "Vinho")
        self.assertFalse(self.flor.ativa)

        self.assertEqual(
            self.client.put(self.url_detalhe, {"nome": "Incompleto"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.put("/api/flores/9999/", payload_put, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        resp_patch = self.client.patch(self.url_detalhe, {"preco_unitario": "19.90"}, format="json")
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.flor.refresh_from_db()
        self.assertEqual(self.flor.preco_unitario, Decimal("19.90"))

        self.assertEqual(
            self.client.patch(self.url_detalhe, {"preco_unitario": "-5.00"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.patch("/api/flores/9999/", {"cor": "Azul"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            self.client.delete(self.url_lista).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        resp_del = self.client.delete(self.url_detalhe)
        self.assertEqual(resp_del.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Flor.objects.filter(id=self.flor.id).exists())
        self.assertEqual(
            self.client.delete(self.url_detalhe).status_code,
            status.HTTP_404_NOT_FOUND,
        )


class ClienteCRUDTests(APITestCase):
    def setUp(self):
        self.url_lista = "/api/clientes/"
        self.cliente = Cliente.objects.create(
            nome="Maria Silva",
            cpf="12345678901",
            email="maria@exemplo.com",
            telefone="98988887777",
        )
        self.url_detalhe = f"/api/clientes/{self.cliente.id}/"

    def test_listar_e_detalhar_cliente_retorna_200_e_404(self):
        resp_lista = self.client.get(self.url_lista)
        self.assertEqual(resp_lista.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(resp_lista.data)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["cpf"], "12345678901")

        resp_detalhe = self.client.get(self.url_detalhe)
        self.assertEqual(resp_detalhe.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_detalhe.data["email"], "maria@exemplo.com")

        self.assertEqual(
            self.client.get("/api/clientes/9999/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_criar_cliente_201_cpf_invalido_400_e_unique_cpf_email_400(self):
        resp_201 = self.client.post(
            self.url_lista,
            {
                "nome": "Joao Souza",
                "cpf": "98765432100",
                "email": "joao@exemplo.com",
                "telefone": "98977776666",
            },
            format="json",
        )
        self.assertEqual(resp_201.status_code, status.HTTP_201_CREATED)
        self.assertIn("criado_em", resp_201.data)

        resp_cpf_curto = self.client.post(
            self.url_lista,
            {
                "nome": "Ana",
                "cpf": "12345",
                "email": "ana@exemplo.com",
                "telefone": "98911112222",
            },
            format="json",
        )
        self.assertEqual(resp_cpf_curto.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("O CPF deve ter 11 dígitos numéricos.", str(resp_cpf_curto.data["cpf"][0]))

        resp_cpf_dup = self.client.post(
            self.url_lista,
            {
                "nome": "Outra Maria",
                "cpf": "12345678901",
                "email": "outra@exemplo.com",
                "telefone": "98911112222",
            },
            format="json",
        )
        self.assertEqual(resp_cpf_dup.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cpf", resp_cpf_dup.data)

        resp_email_dup = self.client.post(
            self.url_lista,
            {
                "nome": "Outro Email",
                "cpf": "11122233344",
                "email": "maria@exemplo.com",
                "telefone": "98911112222",
            },
            format="json",
        )
        self.assertEqual(resp_email_dup.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", resp_email_dup.data)

    def test_put_patch_delete_e_405_em_cliente(self):
        payload_put = {
            "nome": "Maria Clara Silva",
            "cpf": "12345678901",
            "email": "mariaclara@exemplo.com",
            "telefone": "98988880000",
        }
        resp_put = self.client.put(self.url_detalhe, payload_put, format="json")
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.email, "mariaclara@exemplo.com")

        self.assertEqual(
            self.client.put(self.url_detalhe, {"nome": "Incompleto"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.put("/api/clientes/9999/", payload_put, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        resp_patch = self.client.patch(self.url_detalhe, {"telefone": "98999991111"}, format="json")
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.telefone, "98999991111")

        self.assertEqual(
            self.client.patch(self.url_detalhe, {"cpf": "abc"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.patch("/api/clientes/9999/", {"telefone": "98900000000"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            self.client.delete(self.url_lista).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        resp_del = self.client.delete(self.url_detalhe)
        self.assertEqual(resp_del.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Cliente.objects.filter(id=self.cliente.id).exists())
        self.assertEqual(
            self.client.delete(self.url_detalhe).status_code,
            status.HTTP_404_NOT_FOUND,
        )


class EncomendaCRUDTests(APITestCase):
    def setUp(self):
        self.url_lista = "/api/encomendas/"
        self.cliente = Cliente.objects.create(
            nome="Carlos Lima",
            cpf="55566677788",
            email="carlos@exemplo.com",
            telefone="98987654321",
        )
        self.arranjo = Arranjo.objects.create(
            nome="Buque Luxo",
            tipo_flor="Rosa",
            ocasiao="casamento",
            preco=Decimal("150.00"),
            estoque=5,
            disponivel=True,
        )
        self.encomenda = Encomenda.objects.create(
            codigo="ENC-100",
            cliente=self.cliente,
            arranjo=self.arranjo,
            quantidade=2,
            data_entrega=date(2026, 12, 25),
            endereco_entrega="Rua das Palmeiras, 50",
            status="pendente",
        )
        self.url_detalhe = f"/api/encomendas/{self.encomenda.id}/"

    def test_listar_e_detalhar_encomenda_retorna_200_valor_total_e_404(self):
        resp_lista = self.client.get(self.url_lista)
        self.assertEqual(resp_lista.status_code, status.HTTP_200_OK)
        itens = extrair_itens_listagem(resp_lista.data)
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["valor_total"], "300.00")

        resp_detalhe = self.client.get(self.url_detalhe)
        self.assertEqual(resp_detalhe.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_detalhe.data["codigo"], "ENC-100")

        self.assertEqual(
            self.client.get("/api/encomendas/9999/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_criar_encomenda_201_validacoes_400_e_codigo_unique_400(self):
        resp_201 = self.client.post(
            self.url_lista,
            {
                "codigo": "ENC-101",
                "cliente": self.cliente.id,
                "arranjo": self.arranjo.id,
                "quantidade": 3,
                "data_entrega": "2026-12-30",
                "endereco_entrega": "Av. Litoranea, 10",
                "status": "pendente",
            },
            format="json",
        )
        self.assertEqual(resp_201.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp_201.data["valor_total"], "450.00")

        resp_qtd_zero = self.client.post(
            self.url_lista,
            {
                "codigo": "ENC-102",
                "cliente": self.cliente.id,
                "arranjo": self.arranjo.id,
                "quantidade": 0,
                "data_entrega": "2026-12-30",
                "endereco_entrega": "Av. Litoranea, 10",
            },
            format="json",
        )
        self.assertEqual(resp_qtd_zero.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("A quantidade deve ser maior que zero.", str(resp_qtd_zero.data["quantidade"][0]))

        resp_fk_invalida = self.client.post(
            self.url_lista,
            {
                "codigo": "ENC-103",
                "cliente": 9999,
                "arranjo": 9999,
                "quantidade": 1,
                "data_entrega": "2026-12-30",
                "endereco_entrega": "Av. Litoranea, 10",
            },
            format="json",
        )
        self.assertEqual(resp_fk_invalida.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cliente", resp_fk_invalida.data)
        self.assertIn("arranjo", resp_fk_invalida.data)

        resp_cod_dup = self.client.post(
            self.url_lista,
            {
                "codigo": "ENC-100",
                "cliente": self.cliente.id,
                "arranjo": self.arranjo.id,
                "quantidade": 1,
                "data_entrega": "2026-12-30",
                "endereco_entrega": "Av. Litoranea, 10",
            },
            format="json",
        )
        self.assertEqual(resp_cod_dup.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("codigo", resp_cod_dup.data)

    def test_put_patch_delete_e_405_em_encomenda(self):
        payload_put = {
            "codigo": "ENC-100",
            "cliente": self.cliente.id,
            "arranjo": self.arranjo.id,
            "quantidade": 4,
            "data_entrega": "2026-12-28",
            "endereco_entrega": "Rua Nova, 99",
            "status": "entregue",
        }
        resp_put = self.client.put(self.url_detalhe, payload_put, format="json")
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_put.data["valor_total"], "600.00")
        self.encomenda.refresh_from_db()
        self.assertEqual(self.encomenda.status, "entregue")

        self.assertEqual(
            self.client.put(self.url_detalhe, {"codigo": "SO-CODIGO"}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.put("/api/encomendas/9999/", payload_put, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        resp_patch = self.client.patch(self.url_detalhe, {"status": "cancelada"}, format="json")
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.encomenda.refresh_from_db()
        self.assertEqual(self.encomenda.status, "cancelada")

        self.assertEqual(
            self.client.patch(self.url_detalhe, {"quantidade": 0}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.patch("/api/encomendas/9999/", {"status": "entregue"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            self.client.delete(self.url_lista).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        resp_del = self.client.delete(self.url_detalhe)
        self.assertEqual(resp_del.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Encomenda.objects.filter(id=self.encomenda.id).exists())
        self.assertEqual(
            self.client.delete(self.url_detalhe).status_code,
            status.HTTP_404_NOT_FOUND,
        )


class ArranjoRelacionamentoEIntegridadeTests(APITestCase):
    def setUp(self):
        self.flor_rosa = Flor.objects.create(
            nome="Rosa Rubi",
            cor="Vermelha",
            preco_unitario=Decimal("14.00"),
            ativa=True,
        )
        self.flor_tulipa = Flor.objects.create(
            nome="Tulipa Real",
            cor="Amarela",
            preco_unitario=Decimal("20.00"),
            ativa=True,
        )
        self.arranjo_rosa = Arranjo.objects.create(
            nome="Buque Rubi",
            tipo_flor="Rosa",
            ocasiao="aniversario",
            preco=Decimal("140.00"),
            estoque=3,
            disponivel=True,
            flor=self.flor_rosa,
        )
        self.arranjo_tulipa = Arranjo.objects.create(
            nome="Arranjo Tulipas",
            tipo_flor="Tulipa",
            ocasiao="casamento",
            preco=Decimal("220.00"),
            estoque=2,
            disponivel=True,
            flor=self.flor_tulipa,
        )
        self.cliente = Cliente.objects.create(
            nome="Fernanda Costa",
            cpf="22233344455",
            email="fernanda@exemplo.com",
            telefone="98988776655",
        )
        self.encomenda = Encomenda.objects.create(
            codigo="ENC-900",
            cliente=self.cliente,
            arranjo=self.arranjo_rosa,
            quantidade=1,
            data_entrega=date(2026, 12, 24),
            endereco_entrega="Rua do Sol, 321",
            status="pendente",
        )

    def test_arranjo_com_fk_flor_inexistente_ou_nao_numerica_retorna_400(self):
        payload_fk_inexistente = {
            "nome": "Arranjo Sem Flor Valida",
            "tipo_flor": "Rosa",
            "ocasiao": "outro",
            "preco": "99.90",
            "estoque": 2,
            "disponivel": True,
            "flor": 9999,
        }
        resp_post = self.client.post("/api/arranjos/", payload_fk_inexistente, format="json")
        self.assertEqual(resp_post.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("flor", resp_post.data)
        self.assertIn("A flor informada não existe.", str(resp_post.data["flor"][0]))

        resp_patch = self.client.patch(
            f"/api/arranjos/{self.arranjo_rosa.id}/",
            {"flor": 9999},
            format="json",
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("A flor informada não existe.", str(resp_patch.data["flor"][0]))

        payload_fk_texto = {**payload_fk_inexistente, "flor": "abc"}
        resp_texto = self.client.post("/api/arranjos/", payload_fk_texto, format="json")
        self.assertEqual(resp_texto.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("flor", resp_texto.data)

    def test_filtrar_arranjos_pela_relacao_flor(self):
        resp_rosa = self.client.get(f"/api/arranjos/?flor={self.flor_rosa.id}")
        self.assertEqual(resp_rosa.status_code, status.HTTP_200_OK)
        itens_rosa = extrair_itens_listagem(resp_rosa.data)
        self.assertEqual(len(itens_rosa), 1)
        self.assertEqual(itens_rosa[0]["id"], self.arranjo_rosa.id)

        resp_tulipa = self.client.get(f"/api/arranjos/?flor={self.flor_tulipa.id}")
        self.assertEqual(resp_tulipa.status_code, status.HTTP_200_OK)
        itens_tulipa = extrair_itens_listagem(resp_tulipa.data)
        self.assertEqual(len(itens_tulipa), 1)
        self.assertEqual(itens_tulipa[0]["id"], self.arranjo_tulipa.id)

        resp_invalido = self.client.get("/api/arranjos/?flor=abc")
        self.assertEqual(resp_invalido.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("flor", resp_invalido.data)

    def test_excluir_cliente_protegido_em_uso_retorna_409_conflict(self):
        response = self.client.delete(f"/api/clientes/{self.cliente.id}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("erro", response.data)
        self.assertIn("cliente", response.data["erro"])
        self.assertTrue(Cliente.objects.filter(id=self.cliente.id).exists())

    def test_excluir_arranjo_protegido_em_uso_retorna_409_conflict(self):
        response = self.client.delete(f"/api/arranjos/{self.arranjo_rosa.id}/")
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("erro", response.data)
        self.assertIn("arranjo", response.data["erro"])
        self.assertTrue(Arranjo.objects.filter(id=self.arranjo_rosa.id).exists())

    def test_excluir_flor_em_uso_aplica_set_null_e_retorna_204(self):
        response = self.client.delete(f"/api/flores/{self.flor_rosa.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Flor.objects.filter(id=self.flor_rosa.id).exists())
        self.arranjo_rosa.refresh_from_db()
        self.assertIsNone(self.arranjo_rosa.flor)
