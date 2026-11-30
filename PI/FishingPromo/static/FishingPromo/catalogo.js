const api = document.body.dataset.api;
const catalogo = document.querySelector("#catalogo");
const resumo = document.querySelector("#resumo");
const cadastro = document.querySelector("#cadastro");
const edicao = document.querySelector("#edicao");
const formEdicao = edicao.querySelector("form");
const modelo = document.querySelector("#modelo-card");
const imagensIniciais = [...document.querySelector("#imagens-iniciais").content.children];
const aviso = document.querySelector("#aviso");
const token = cadastro.elements.csrfmiddlewaretoken.value;
const moeda = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const carrinho = new Map();
let equipamentos = [];
let idEdicao = null;

async function requisicao(url, metodo = "GET", dados) {
    const resposta = await fetch(url, {
        method: metodo,
        headers: { "Content-Type": "application/json", "X-CSRFToken": token },
        body: dados === undefined ? undefined : JSON.stringify(dados),
        credentials: "same-origin",
    });
    if (resposta.status === 204) return;
    const resultado = await resposta.json().catch(() => null);
    if (!resposta.ok || resultado === null) {
        throw new Error(resultado?.erro || "Não foi possível acessar a API. Tente novamente.");
    }
    return resultado;
}

function renderizarCarrinho() {
    const lista = document.querySelector("#itens-carrinho");
    lista.replaceChildren();
    let unidades = 0;
    for (const item of equipamentos) {
        const quantidade = carrinho.get(item.id);
        if (!quantidade) continue;
        unidades += quantidade;
        const linha = document.createElement("li");
        const descricao = document.createElement("span");
        descricao.textContent = `${quantidade} × ${item.nome_modelo}`;
        const remover = document.createElement("button");
        remover.type = "button";
        remover.className = "alternativo";
        remover.textContent = "Remover";
        remover.setAttribute("aria-label", `Remover ${item.nome_modelo} do carrinho`);
        remover.onclick = () => {
            carrinho.delete(item.id);
            renderizarCarrinho();
            avisar("Equipamento removido do carrinho.");
        };
        linha.append(descricao, remover);
        lista.append(linha);
    }
    document.querySelector("#contador").textContent = unidades;
    document.querySelector("#carrinho-vazio").hidden = unidades > 0;
}

function avisar(mensagem, erro = false) {
    aviso.classList.toggle("aviso-erro", erro);
    aviso.textContent = mensagem;
}

function adicionar(item) {
    const atual = carrinho.get(item.id) || 0;
    if (!item.disponivel || atual >= item.quantidade) {
        avisar("Tentativa de adicionar ao carrinho, mas não há estoque disponível.", true);
        return;
    }
    carrinho.set(item.id, atual + 1);
    renderizarCarrinho();
    avisar(`${item.nome_modelo} adicionado ao carrinho.`);
}

function abrirEdicao(item) {
    idEdicao = item.id;
    document.querySelector("#item-edicao").textContent = item.nome_modelo;
    formEdicao.elements.preco.value = item.preco.replace(".", ",");
    formEdicao.elements.quantidade.value = item.quantidade;
    formEdicao.elements.disponivel.checked = item.disponivel;
    formEdicao.querySelector(".erro").textContent = "";
    edicao.showModal();
}

async function excluir(item) {
    if (!window.confirm(`Excluir ${item.nome_modelo} do catálogo?`)) return;
    try {
        await requisicao(`${api}${item.id}/`, "DELETE");
        equipamentos = equipamentos.filter((equipamento) => equipamento.id !== item.id);
        carrinho.delete(item.id);
        renderizar();
        avisar("Equipamento excluído.");
    } catch (erro) {
        avisar(erro.message, true);
    }
}

function renderizar() {
    catalogo.replaceChildren();
    const total = equipamentos.length;
    resumo.textContent = total ? `${total} ${total === 1 ? "equipamento" : "equipamentos"}` : "Nenhum equipamento cadastrado.";
    for (const item of equipamentos) {
        const card = modelo.content.cloneNode(true);
        const emEstoque = item.disponivel && item.quantidade > 0;
        const imagemInicial = imagensIniciais.find(({dataset}) =>
            dataset.nome === item.nome_modelo && dataset.marca === item.marca);
        const imagemUrl = item.imagem_url || imagemInicial?.dataset.src;
        if (imagemUrl) {
            const imagem = card.querySelector(".miniatura img");
            const placeholder = card.querySelector(".sem-imagem");
            imagem.onload = () => { placeholder.hidden = true; };
            imagem.onerror = () => { imagem.hidden = true; };
            imagem.alt = item.nome_modelo;
            imagem.hidden = false;
            imagem.src = imagemUrl;
        }
        card.querySelector(".categoria").textContent = item.tipo || "Equipamento";
        card.querySelector("h3").textContent = item.nome_modelo;
        card.querySelector(".marca").textContent = item.ano ? `${item.marca} · ${item.ano}` : item.marca;
        card.querySelector(".preco").textContent = moeda.format(item.preco);
        const estoque = card.querySelector(".estoque");
        estoque.textContent = emEstoque ? `Em estoque · ${item.quantidade} un.` : "Indisponível";
        estoque.classList.toggle("disponivel", emEstoque);
        const botaoAdicionar = card.querySelector(".adicionar");
        botaoAdicionar.disabled = !emEstoque;
        if (!emEstoque) botaoAdicionar.textContent = "Produto indisponível";
        botaoAdicionar.onclick = () => adicionar(item);
        card.querySelector(".editar").onclick = () => abrirEdicao(item);
        card.querySelector(".excluir").onclick = () => excluir(item);
        catalogo.append(card);
    }
    renderizarCarrinho();
}

function inteiro(campo, padrao) {
    if (campo.validity.badInput) throw new Error(`Informe um número inteiro no campo ${campo.name}.`);
    return campo.value === "" ? padrao : Number(campo.value);
}

function camposEstoque(form) {
    return {
        preco: form.elements.preco.value.trim().replace(",", "."),
        quantidade: inteiro(form.elements.quantidade, 0),
        disponivel: form.elements.disponivel.checked,
    };
}

function salvar(form, processar) {
    form.addEventListener("submit", async (evento) => {
        evento.preventDefault();
        const erro = form.querySelector(".erro");
        const botao = form.querySelector('button[type="submit"]');
        erro.textContent = "";
        botao.disabled = true;
        try {
            await processar();
        } catch (falha) {
            erro.textContent = falha.message;
        } finally {
            botao.disabled = false;
        }
    });
}

salvar(cadastro, async () => {
    const item = await requisicao(api, "POST", {
        nome_modelo: cadastro.elements.nome_modelo.value,
        marca: cadastro.elements.marca.value,
        tipo: cadastro.elements.tipo.value,
        ano: inteiro(cadastro.elements.ano, null),
        imagem_url: cadastro.elements.imagem_url.value.trim(),
        ...camposEstoque(cadastro),
    });
    equipamentos.push(item);
    cadastro.reset();
    renderizar();
    avisar("Equipamento cadastrado.");
});

salvar(formEdicao, async () => {
    const item = await requisicao(`${api}${idEdicao}/`, "PUT", camposEstoque(formEdicao));
    equipamentos = equipamentos.map((equipamento) => equipamento.id === item.id ? item : equipamento);
    edicao.close();
    renderizar();
    avisar("Preço e estoque atualizados.");
});

document.querySelector("#cancelar").onclick = () => edicao.close();

requisicao(api).then((dados) => {
    equipamentos = dados.equipamentos;
    renderizar();
}).catch((erro) => {
    resumo.textContent = erro.message;
    avisar(erro.message, true);
});
