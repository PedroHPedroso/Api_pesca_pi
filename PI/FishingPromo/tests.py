import json

from django.contrib import admin
from django.test import Client, TestCase
from django.urls import reverse

from .models import Equipamento


class EquipamentosTests(TestCase):
    fixtures = ["dados.json"]

    def setUp(self):
        self.url = reverse("equipamentos")
        self.item_url = reverse("equipamento", args=[1])
        self.cliente = Client(enforce_csrf_checks=True)
        pagina = self.cliente.get(reverse("catalogo"))
        self.assertContains(pagina, "Novo equipamento")
        self.csrf = {"X-CSRFToken": self.cliente.cookies["csrftoken"].value}

    def enviar(self, metodo, url, dados):
        corpo = dados if isinstance(dados, str) else json.dumps(dados)
        return self.cliente.generic(
            metodo, url, corpo, content_type="application/json", headers=self.csrf,
        )

    def test_catalogo_e_admin(self):
        resposta = self.cliente.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.json()["equipamentos"]), 3)
        detalhe = self.cliente.get(self.item_url)
        self.assertEqual(detalhe.status_code, 200)
        self.assertEqual(detalhe.json()["preco"], "229.90")
        self.assertTrue(admin.site.is_registered(Equipamento))

    def test_cadastrar_alterar_e_excluir(self):
        imagem_url = "https://example.com/isca.jpg"
        resposta = self.enviar("POST", self.url, {
            "nome_modelo": "Isca X", "marca": "Marca", "preco": "1.20", "imagem_url": imagem_url,
        })
        self.assertEqual(resposta.status_code, 201)
        criado = resposta.json()
        self.assertEqual(criado["quantidade"], 0)
        self.assertFalse(criado["disponivel"])
        self.assertIsNone(criado["ano"])
        self.assertEqual(criado["imagem_url"], imagem_url)
        detalhe = reverse("equipamento", args=[criado["id"]])

        resposta = self.enviar("PUT", detalhe, {"preco": "5.00", "disponivel": True, "quantidade": 3})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {**criado, "preco": "5.00", "disponivel": True, "quantidade": 3})
        self.assertEqual(self.cliente.get(detalhe).json(), resposta.json())
        removido = self.cliente.delete(detalhe, headers=self.csrf)
        self.assertEqual(removido.status_code, 204)
        self.assertEqual(removido.content, b"")
        self.assertEqual(self.cliente.get(detalhe).status_code, 404)

    def test_400_e_csrf(self):
        resposta = self.enviar("POST", self.url, {"nome_modelo": "  "})
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(set(resposta.json()["campos"]), {"nome_modelo", "marca", "preco"})
        for dados in (
            {"preco": "0.005"}, {"preco": "-1"}, {"quantidade": -1},
            {"disponivel": "false"}, {"imagem_url": "ftp://example.com/isca.jpg"}, [],
        ):
            with self.subTest(dados=dados):
                resposta = self.enviar("PUT", self.item_url, dados)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("erro", resposta.json())
        resposta = self.enviar("POST", self.url, "{")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("erro", resposta.json())
        self.assertEqual(self.cliente.post(self.url, {}, content_type="application/json").status_code, 403)

    def test_404_em_json(self):
        url = reverse("equipamento", args=[999])
        for metodo in ("GET", "PUT", "DELETE"):
            with self.subTest(metodo=metodo):
                resposta = self.enviar(metodo, url, {})
                self.assertEqual(resposta.status_code, 404)
                self.assertIn("erro", resposta.json())
