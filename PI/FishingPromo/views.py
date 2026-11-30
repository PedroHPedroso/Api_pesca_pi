import json
from decimal import Decimal

from django.forms.models import model_to_dict
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.csrf import csrf_failure

from .forms import EquipamentoForm
from .models import Equipamento


def pagina(request):
    return render(request, "FishingPromo/index.html")


def falha_csrf(request, reason=""):
    if request.path.startswith("/api/"):
        return JsonResponse({"erro": "Token CSRF inválido. Atualize a página."}, status=403)
    return csrf_failure(request, reason=reason)


def equipamento_para_dict(item):
    return {"id": item.pk, **model_to_dict(item, fields=EquipamentoForm.Meta.fields)}


def salvar_equipamento(request, item=None):
    try:
        dados = json.loads(request.body, parse_float=Decimal)
    except (ValueError, RecursionError):
        return JsonResponse({"erro": "O corpo da requisição contém JSON inválido."}, status=400)
    if not isinstance(dados, dict):
        return JsonResponse({"erro": "Envie um objeto JSON."}, status=400)

    tipos = {
        "nome_modelo": (str,), "marca": (str,), "tipo": (str,),
        "preco": (str, int, Decimal), "ano": (int, type(None)),
        "disponivel": (bool,), "quantidade": (int,), "imagem_url": (str,),
    }
    for campo, valor in dados.items():
        if campo not in tipos:
            return JsonResponse({"erro": f"Campo desconhecido: {campo}."}, status=400)
        if type(valor) not in tipos[campo]:
            return JsonResponse({"erro": f"Valor inválido para o campo {campo}."}, status=400)

    valores = model_to_dict(item or Equipamento(), fields=EquipamentoForm.Meta.fields)
    form = EquipamentoForm({**valores, **dados}, instance=item)
    if not form.is_valid():
        erros = {campo: list(mensagens) for campo, mensagens in form.errors.items()}
        nomes = ", ".join(str(form.fields[campo].label) for campo in erros if campo in form.fields)
        return JsonResponse({"erro": f"Confira os campos: {nomes}.", "campos": erros}, status=400)
    return JsonResponse(equipamento_para_dict(form.save()), status=201 if item is None else 200)


def metodo_invalido(permitidos):
    return JsonResponse({"erro": "Método não permitido."}, status=405, headers={"Allow": permitidos})


def equipamentos(request):
    if request.method == "GET":
        return JsonResponse({"equipamentos": [equipamento_para_dict(item) for item in Equipamento.objects.all()]})
    if request.method == "POST":
        return salvar_equipamento(request)
    return metodo_invalido("GET, POST")


def equipamento(request, pk):
    if request.method not in ("GET", "PUT", "DELETE"):
        return metodo_invalido("GET, PUT, DELETE")
    # SQLite só representa chaves de até 64 bits com sinal.
    item = Equipamento.objects.filter(pk=pk).first() if pk <= 2**63 - 1 else None
    if item is None:
        return JsonResponse({"erro": "Equipamento não encontrado."}, status=404)
    if request.method == "GET":
        return JsonResponse(equipamento_para_dict(item))
    if request.method == "PUT":
        return salvar_equipamento(request, item)
    item.delete()
    return HttpResponse(status=204)
