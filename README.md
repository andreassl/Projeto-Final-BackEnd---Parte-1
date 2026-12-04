# API Floricultura - Grupo 29

Projeto desenvolvido como parte do Desafio Final Back-end - Parte 1, do Programa Trilhas Inova.

## Integrantes

- André Luiz Freitas Mauriz Moura - Líder / Integrador
- João Ricardo Silva Brandão - Modelagem
- Magno Brito Carneiro - API
- Clauber Martins Pinto - Qualidade (QA)
- Vitória de Sousa Gomes - Documentação

## Sobre o projeto

A API da Floricultura tem como objetivo auxiliar no gerenciamento de uma floricultura que trabalha com a montagem de arranjos florais e entregas em datas especiais.

O sistema permite cadastrar, consultar, atualizar e remover arranjos, além de controlar o estoque e a disponibilidade dos produtos para encomendas.

## Instalação e execução
### Pré-requisitos

• Python instalado.
• Git instalado.
• Editor de código, como o Visual Studio Code.

### 1. Clonar o repositório

```bash
git clone https://github.com/andreassl/Projeto-Final-BackEnd---Parte-1.git
```

### 2. Acessar a pasta do projeto

```bash
cd Projeto-Final-BackEnd---Parte-1
```

### 3. Criar um ambiente virtual

```bash
python -m venv venv
```

### 4. Ativar o ambiente virtual

No Windows:

```bash
venv\Scripts\activate
```

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Aplicar as migrações do banco de dados

```bash
python manage.py migrate
```

### 7. Iniciar o servidor

```bash
python manage.py runserver
```

Após iniciar o servidor, a API estará disponível em:

`http://127.0.0.1:8000/api/arranjos/`

## Endpoints da API

| Método | Rota | Descrição | Status |
|:---:|---|---|:---:|
| GET | `/api/arranjos/` | Lista os arranjos | 200 |
| POST | `/api/arranjos/` | Cadastra um arranjo | 201 |
| GET | `/api/arranjos/{id}/` | Consulta um arranjo | 200 |
| PUT | `/api/arranjos/{id}/` | Atualiza um arranjo | 200 |
| PATCH | `/api/arranjos/{id}/` | Atualiza parcialmente um arranjo | 200 |
| DELETE | `/api/arranjos/{id}/` | Exclui um arranjo | 204 |
| POST | `/api/arranjos/{id}/encomendar/` | Realiza uma encomenda | 200 |
| GET | `/api/arranjos/resumo/` | Exibe o resumo do estoque | 200 |

Os exemplos e requisições utilizam como endereço base:

`http://127.0.0.1:8000`


### Filtros disponíveis

A listagem de arranjos permite filtrar os registros pelos seguintes parâmetros:

| Parâmetro | Exemplo | Descrição |
|---|---|---|
| `ocasiao` | `?ocasiao=casamento` | Filtra arranjos pela ocasião |
| `disponivel` | `?disponivel=true` | Exibe apenas arranjos disponíveis |
| `disponivel` | `?disponivel=false` | Exibe arranjos indisponíveis |

Os filtros podem ser combinados na mesma requisição.

Exemplo:

`GET /api/arranjos/?ocasiao=casamento&disponivel=true`

## Exemplos de requisições e respostas

### 1. Cadastrar um arranjo

Método: POST

Rota: `/api/arranjos/`

Corpo da requisição:

```json
{
    "nome": "Buque de Rosas Vermelhas",
    "tipo_flor": "Rosa",
    "ocasiao": "aniversario",
    "preco": "149.90",
    "estoque": 2,
    "disponivel": true
}
```

Status HTTP: 201 Created

Resposta:

```json
{
    "id": 1,
    "nome": "Buque de Rosas Vermelhas",
    "tipo_flor": "Rosa",
    "ocasiao": "aniversario",
    "preco": "149.90",
    "estoque": 2,
    "disponivel": true,
    "criado_em": "2026-12-04T14:35:07.502971-03:00"
}
```

### 2. Listar todos os arranjos

Método: GET

Rota: `/api/arranjos/`

Status HTTP: `200 OK`

Resposta:

```json
[
    {
        "id": 1,
        "nome": "Buque de Rosas Vermelhas",
        "tipo_flor": "Rosa",
        "ocasiao": "aniversario",
        "preco": "149.90",
        "estoque": 2,
        "disponivel": true,
        "criado_em": "2026-12-04T14:35:07.502971-03:00"
    }
]
```

### 3. Consultar um arranjo específico

Método: GET

Rota: `/api/arranjos/1/`

Status HTTP: `200 OK`

Resposta:

```json
{
    "id": 1,
    "nome": "Buque de Rosas Vermelhas",
    "tipo_flor": "Rosa",
    "ocasiao": "aniversario",
    "preco": "149.90",
    "estoque": 2,
    "disponivel": true,
    "criado_em": "2026-12-04T14:35:07.502971-03:00"
}
```

### 4. Atualizar um arranjo completamente

Método: PUT

Rota: `/api/arranjos/1/`

Corpo da requisição:

```json
{
    "nome": "Arranjo de Orquideas Brancas",
    "tipo_flor": "Orquidea",
    "ocasiao": "casamento",
    "preco": "289.50",
    "estoque": 1,
    "disponivel": true
}
```

Status HTTP: 200 OK

Resposta:

```json
{
    "id": 1,
    "nome": "Arranjo de Orquideas Brancas",
    "tipo_flor": "Orquidea",
    "ocasiao": "casamento",
    "preco": "289.50",
    "estoque": 1,
    "disponivel": true,
    "criado_em": "2026-12-04T14:35:07.502971-03:00"
}
```

### 5. Atualizar parcialmente um arranjo

Método: PATCH

Rota: `/api/arranjos/1/`

**Corpo da requisição:**

```json
{
    "preco": "259.90",
    "estoque": 2
}
```
Status HTTP: 200 OK

Resposta:

```json
{
    "id": 1,
    "nome": "Arranjo de Orquideas Brancas",
    "tipo_flor": "Orquidea",
    "ocasiao": "casamento",
    "preco": "259.90",
    "estoque": 2,
    "disponivel": true,
    "criado_em": "2026-12-04T14:35:07.502971-03:00"
}
```

### 6. Encomendar um arranjo

Método: POST

Rota: `/api/arranjos/1/encomendar/`

Status HTTP: `200 OK`

Resposta:

```json
{
    "id": 1,
    "nome": "Arranjo de Orquideas Brancas",
    "tipo_flor": "Orquidea",
    "ocasiao": "casamento",
    "preco": "259.90",
    "estoque": 1,
    "disponivel": true,
    "criado_em": "2026-12-04T14:35:07.502971-03:00"
}
```

### 7. Consultar o resumo do estoque

Método: GET

Rota: `/api/arranjos/resumo/`

Status HTTP: `200 OK`

Resposta:

```json
{
    "total_arranjos": 1,
    "disponiveis": 1,
    "indisponiveis": 0,
    "estoque_total": 1
}
```

### 8. Encomendar até zerar o estoque

Método: POST

Rota: `/api/arranjos/1/encomendar/`

Status HTTP: `200 OK`

Resposta:

```json
{
    "id": 1,
    "nome": "Arranjo de Orquideas Brancas",
    "tipo_flor": "Orquidea",
    "ocasiao": "casamento",
    "preco": "259.90",
    "estoque": 0,
    "disponivel": false,
    "criado_em": "2026-12-04T14:35:07.502971-03:00"
}
```

### 9. Tentar encomendar um arranjo sem estoque

Método: POST

Rota: `/api/arranjos/1/encomendar/`

Status HTTP: `409 Conflict`

Resposta:

```json
{
    "erro": "Arranjo sem estoque disponível para encomenda."
}
```

### 10. Filtrar arranjos por ocasião

Método: GET

Rota: `/api/arranjos/?ocasiao=casamento`

**Status HTTP:** `200 OK`

**Resposta:**

```json
[
    {
        "id": 1,
        "nome": "Arranjo de Orquideas Brancas",
        "tipo_flor": "Orquidea",
        "ocasiao": "casamento",
        "preco": "259.90",
        "estoque": 0,
        "disponivel": false,
        "criado_em": "2026-12-04T14:35:07.502971-03:00"
    }
]
```

### 11. Filtrar arranjos indisponíveis

Método: GET

Rota: `/api/arranjos/?disponivel=false`

Status HTTP: `200 OK`

Resposta:

```json
[
    {
        "id": 1,
        "nome": "Arranjo de Orquideas Brancas",
        "tipo_flor": "Orquidea",
        "ocasiao": "casamento",
        "preco": "259.90",
        "estoque": 0,
        "disponivel": false,
        "criado_em": "2026-12-04T14:35:07.502971-03:00"
    }
]
```

### 12. Combinar filtros de ocasião e disponibilidade

Método: GET

Rota: `/api/arranjos/?ocasiao=casamento&disponivel=false`

Status HTTP: `200 OK`

Resposta:

```json
[
    {
        "id": 1,
        "nome": "Arranjo de Orquideas Brancas",
        "tipo_flor": "Orquidea",
        "ocasiao": "casamento",
        "preco": "259.90",
        "estoque": 0,
        "disponivel": false,
        "criado_em": "2026-12-04T14:35:07.502971-03:00"
    }
]
```

### 13. Consultar um arranjo inexistente

Método: GET

Rota: `/api/arranjos/9999/`

Status HTTP: `404 Not Found`

Resposta:

```json
{
    "detail": "No Arranjo matches the given query."
}
```

### 14. Tentar cadastrar um arranjo com dados inválidos

Método: POST

Rota: `/api/arranjos/`

Corpo da requisição:

```json
{
    "nome": "Arranjo Invalido",
    "tipo_flor": "Rosa",
    "ocasiao": "aniversario",
    "preco": "0.00",
    "estoque": -3
}
```

Status HTTP: 400 Bad Request

Resposta:

```json
{
    "preco": [
        "O preço deve ser maior que zero."
    ],
    "estoque": [
        "O estoque não pode ser negativo."
    ]
}
```

### 15. Excluir um arranjo

Método: DELETE

Rota: `/api/arranjos/1/`

Status HTTP:* `204 No Content`

Resposta: Sem conteúdo.

### 16. Consultar um arranjo após sua exclusão

Método: GET

Rota: `/api/arranjos/1/`

Status HTTP: `404 Not Found`

Resposta:

```json
{
    "detail": "No Arranjo matches the given query."
}
```

### 17. Tentar utilizar um método não permitido

Método: POST

Rota: `/api/arranjos/resumo/`

Status HTTP: `405 Method Not Allowed`

Resposta:

```json
{
    "detail": "Método \"POST\" não é permitido."
}
```

## Testes automatizados

O projeto possui 18 testes automatizados, organizados em três classes:

- ArranjoCRUDTests: 9 testes relacionados às operações CRUD e respostas HTTP.
- ArranjoFiltrosEResumoTests: 6 testes relacionados aos filtros e ao resumo do estoque.
- ArranjoEncomendarTests: 3 testes relacionados às encomendas e ao controle de estoque.

A execução dos testes foi realizada com sucesso, com 18 testes aprovados e nenhuma falha.

### Executar os testes

Com o ambiente virtual ativado, execute:

```bash
    python manage.py test -v 2
```

## Evidências dos testes

As capturas de tela dos testes realizados na API estão disponíveis na pasta `docs/prints/`.

Os registros incluem:
- Testes de cadastro, consulta e atualização de arranjos.
- Testes de filtros e resumo do estoque.
- Testes de encomenda e validação de estoque.
- Testes de respostas HTTP de erro.
- Evidências dos 18 testes automatizados aprovados.
