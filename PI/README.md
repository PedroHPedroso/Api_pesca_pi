# FishingPromo

Trabalho individual de Programação para Internet da UENP. O projeto Django `api_pesca` e seu app `FishingPromo` implementam um catálogo de equipamentos de pesca. A página inicial usa JavaScript e `fetch` para listar, cadastrar, alterar preço e estoque e excluir equipamentos.

## Como rodar

Use Python 3.12 ou 3.13. Em PowerShell, na pasta que contém `manage.py`:

```powershell
python -m venv venv
./venv/Scripts/python.exe -m pip install -r requirements.txt
./venv/Scripts/python.exe manage.py migrate
./venv/Scripts/python.exe manage.py loaddata dados.json
./venv/Scripts/python.exe manage.py runserver
```

O projeto usa SQLite local. Os três registros são distribuídos em `dados.json`. Use `loaddata` na instalação inicial, pois repetir o comando restaura os dados originais desses registros.

## Admin

Crie o administrador local uma vez após executar as migrações, em outro terminal ou antes do `runserver`.

```powershell
.\venv\Scripts\python.exe manage.py createsuperuser --username adminsec
```

- Usuário de teste: `adminsec`
- Senha de teste local: `12345`

Informe a senha duas vezes. Se o Django exibir o aviso de senha fraca, confirme apenas para esta demonstração local. Acesse [o admin Django](http://127.0.0.1:8000/admin/) para consultar os três equipamentos.

## Rotas da API

| Método | URL | Descrição | Respostas |
|---|---|---|---|
| GET | `/api/equipamentos/` | Lista os equipamentos | 200 |
| POST | `/api/equipamentos/` | Cadastra um equipamento | 201, 400 |
| GET | `/api/equipamentos/<id>/` | Busca um equipamento pelo ID | 200, 404 |
| PUT | `/api/equipamentos/<id>/` | Altera os campos enviados | 200, 400, 404 |
| DELETE | `/api/equipamentos/<id>/` | Exclui um equipamento | 204, 404 |

No POST, `nome_modelo`, `marca` e `preco` são obrigatórios. Envie `preco` como string decimal com ponto, por exemplo `"229.90"`. A API devolve o preço como string com duas casas. `tipo`, `ano`, `disponivel` e `quantidade` são opcionais. O estoque começa indisponível, com quantidade zero, quando esses campos são omitidos. As operações de escrita exigem o token CSRF incluído na página.

Para testar pelo console do navegador aberto no catálogo:

```javascript
const token = document.querySelector('[name="csrfmiddlewaretoken"]').value;
const resposta = await fetch("/api/equipamentos/", {
  method: "POST",
  headers: { "Content-Type": "application/json", "X-CSRFToken": token },
  body: JSON.stringify({ nome_modelo: "Alicate de pesca", marca: "Marca teste", preco: "39.90" }),
});
console.log(resposta.status, await resposta.json());
```

## Dados de demonstração

| Produto | Marca | Preço de teste | Estoque de teste |
|---|---|---:|---:|
| [Molinete Sienna 2500 FG](https://fish.shimano.com/en-GB/product/reels/spinning/frontdrag/a0710000020emhkaaw.html) | Shimano | R$ 229,90 | 8 |
| [Carretilha SLX 150 A](https://fish.shimano.com/en-US/product/reels/baitcast/lowprofile/a075f00003c623mqaa.html) | Shimano | R$ 699,90 | 4 |
| [Vara Aird-X](https://daiwa.us/products/aird-x-rods) | Daiwa | R$ 359,90 | 0 |

Os modelos e as marcas vêm dos catálogos oficiais. Preços em reais e quantidades são fictícios e o ano fica em branco. O carrinho é uma simulação em memória da página. Ele bloqueia itens indisponíveis ou acima da quantidade em estoque. Atualizar a página limpa o carrinho.

## Testes

```powershell
.\venv\Scripts\python.exe manage.py test
```
