# FishingPromo

O FishingPromo é um trabalho individual da disciplina de Programação para Internet da Universidade Estadual do Norte do Paraná (UENP). O projeto apresenta um catálogo de equipamentos de pesca e demonstra como uma página web pode consumir uma API própria para consultar e atualizar dados de estoque.

## O que a aplicação faz

- Lista os equipamentos com nome, marca, categoria, preço, imagem e disponibilidade.
- Permite cadastrar equipamentos, editar preço e estoque e excluir registros na página inicial, sem recarregar a página.
- Aceita uma URL de imagem opcional no cadastro e exibe um espaço reservado quando a imagem está ausente ou não carrega.
- Oferece um carrinho demonstrativo que respeita a quantidade em estoque e desabilita a adição de produtos indisponíveis.

## Como o projeto foi construído

O Django fornece a API, valida os cadastros e armazena os equipamentos em um banco SQLite. A interface usa HTML, CSS e JavaScript. As requisições feitas com `fetch` atualizam o catálogo à medida que o usuário realiza as operações.

O catálogo começa com três produtos de demonstração, um molinete Shimano Sienna 2500 FG, uma carretilha Shimano SLX 150 A e uma vara Daiwa Aird-X. Os preços e as quantidades são fictícios, e as imagens são ilustrativas.
