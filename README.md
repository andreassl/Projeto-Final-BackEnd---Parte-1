# API Floricultura - Grupo 29

Projeto desenvolvido como parte do Desafio Final Back-end do Programa Trilhas Inova.

## Integrantes

- André Luiz Freitas Mauriz Moura - Líder / Integrador
- João Ricardo Silva Brandão - Modelagem
- Magno Brito Carneiro - API
- Clauber Martins Pinto - Qualidade (QA)
- Vitória de Sousa Gomes - Documentação

## Sobre o projeto

A API Floricultura tem como objetivo auxiliar no gerenciamento de uma floricultura que trabalha com a montagem de arranjos florais e entregas em datas especiais.

Na Parte 1, foi desenvolvida uma API REST utilizando Django e Django REST Framework, com o banco de dados SQLite.

Na Parte 2, o projeto foi ampliado com a substituição do SQLite pelo MySQL 8.0, executado em um container Docker, e a criação de três novas entidades: Flor, Cliente e Encomenda.

O sistema permite cadastrar, consultar, atualizar e excluir registros, controlar o estoque e a disponibilidade dos arranjos, relacionar flores aos arranjos, cadastrar clientes e registrar encomendas.

## Tecnologias utilizadas

- Python
- Django
- Django REST Framework
- MySQL 8.0
- Docker e Docker Compose
- DBeaver
- Git e GitHub

# 1. Instalação e execução

## Pré-requisitos

Antes de iniciar, é necessário ter instalado:

- Git
- Python 3
- Docker Desktop com Docker Compose

O DBeaver é opcional e pode ser utilizado para visualizar e administrar o banco de dados.

## 1.1 Clonar o repositório

```bash
git clone https://github.com/andreassl/Projeto-Final-BackEnd---Parte-1.git
```

## 1.2 Acessar a pasta do projeto

```bash
cd Projeto-Final-BackEnd---Parte-1
```

## 1.3 Configurar as variáveis de ambiente

Na raiz do projeto, crie uma cópia do arquivo `.env.example` com o nome `.env`.

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Abra o arquivo `.env` e configure as senhas de acesso ao MySQL.

As variáveis utilizadas são:

| Variável              | Finalidade                              |
| --------------------- | --------------------------------------- |
| `MYSQL_ROOT_PASSWORD` | Senha do usuário administrador do MySQL |
| `MYSQL_DATABASE`      | Nome do banco de dados                  |
| `MYSQL_USER`          | Usuário da aplicação                    |
| `MYSQL_PASSWORD`      | Senha do usuário da aplicação           |
| `MYSQL_PORT`          | Porta publicada pelo Docker             |
| `DB_NAME`             | Banco utilizado pelo Django             |
| `DB_USER`             | Usuário utilizado pelo Django           |
| `DB_PASSWORD`         | Senha utilizada pelo Django             |
| `DB_HOST`             | Endereço do servidor MySQL              |
| `DB_PORT`             | Porta de conexão do Django              |

O arquivo `.env` é utilizado pelo Docker Compose e pelo Django para configurar a conexão com o banco de dados.

**Importante:** não envie o arquivo `.env` ao GitHub, pois ele contém informações de acesso. O arquivo `.env.example` deve permanecer no repositório, utilizando apenas valores de exemplo.


## 1.4 Iniciar o MySQL com Docker

Com o Docker Desktop aberto, execute:

```bash
docker compose up -d
```

O comando inicia o container `mysql-floricultura`, utilizando a imagem MySQL 8.0.

O banco de dados utiliza um volume nomeado chamado `mysql_data`, garantindo a persistência dos dados mesmo após a parada do container.

Para verificar o estado do serviço:

```bash
docker compose ps
```

O serviço `db` possui uma verificação de saúde (*healthcheck*) e deve apresentar o estado `healthy` após a inicialização.

## 1.5 Criar e ativar o ambiente virtual

Criar:

```bash
python -m venv venv
```

Ativar no Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

## 1.6 Instalar as dependências

```bash
pip install -r requirements.txt
```

Entre as dependências utilizadas estão Django, Django REST Framework, mysqlclient e python-dotenv.

## 1.7 Aplicar as migrações

Com o banco MySQL em execução, execute:

```bash
python manage.py migrate
```

Esse comando cria e atualiza as tabelas do banco de dados de acordo com as migrações do projeto.

Para verificar se existem alterações nos models que ainda não foram registradas em migrações:

```bash
python manage.py makemigrations --check
```

## 1.8 Criar um superusuário

```bash
python manage.py createsuperuser
```

Siga as instruções do terminal para cadastrar o usuário administrador.

## 1.9 Executar os testes automatizados

```bash
python manage.py test
```

## 1.10 Iniciar o servidor

```bash
python manage.py runserver
```

A API ficará disponível em:

`http://127.0.0.1:8000/`

A interface administrativa ficará disponível em:

`http://127.0.0.1:8000/admin/`

As rotas da API começam com:

`http://127.0.0.1:8000/api/`

# 2. Modelagem do banco de dados

O banco de dados possui quatro entidades principais:

- **Arranjo:** armazena os dados dos arranjos florais e sua disponibilidade em estoque.
- **Flor:** armazena informações sobre as flores utilizadas nos arranjos.
- **Cliente:** armazena os dados dos clientes da floricultura.
- **Encomenda:** registra as encomendas realizadas, relacionando clientes e arranjos.

## 2.1 Diagrama Entidade-Relacionamento (ER)

O diagrama representa as quatro entidades e seus relacionamentos por meio de chaves estrangeiras.

```mermaid
erDiagram
    FLOR o|--o{ ARRANJO : "flor (SET_NULL)"
    CLIENTE ||--o{ ENCOMENDA : "cliente (PROTECT)"
    ARRANJO ||--o{ ENCOMENDA : "arranjo (PROTECT)"

    FLOR {
        int id PK
        string nome UK
        string cor
        decimal preco_unitario
        boolean ativa
    }

    ARRANJO {
        int id PK
        string nome
        string tipo_flor
        string ocasiao
        decimal preco
        int estoque
        boolean disponivel
        datetime criado_em
        int flor_id FK
    }

    CLIENTE {
        int id PK
        string nome
        string cpf UK
        string email UK
        string telefone
        datetime criado_em
    }

    ENCOMENDA {
        int id PK
        string codigo UK
        int cliente_id FK
        int arranjo_id FK
        int quantidade
        date data_entrega
        string endereco_entrega
        string status
        datetime criado_em
    }
```

## 2.2 Descrição das entidades e campos

### Arranjo

| Campo | Tipo | Descrição |
|---|---|---|
| id | AutoField | Identificador do arranjo |
| nome | CharField | Nome do arranjo |
| tipo_flor | CharField | Tipo de flor informado no arranjo |
| ocasiao | CharField | Ocasião do arranjo |
| preco | DecimalField | Preço do arranjo |
| estoque | IntegerField | Quantidade disponível |
| disponivel | BooleanField | Indica se está disponível |
| criado_em | DateTimeField | Data de criação |
| flor | ForeignKey | Flor relacionada ao arranjo |

### Flor

| Campo | Tipo | Descrição |
|---|---|---|
| id | AutoField | Identificador da flor |
| nome | CharField | Nome da flor |
| cor | CharField | Cor da flor |
| preco_unitario | DecimalField | Preço unitário |
| ativa | BooleanField | Indica se a flor está ativa |

O campo `nome` possui restrição `unique=True`, impedindo o cadastro de nomes de flores repetidos.

### Cliente

| Campo | Tipo | Descrição |
|---|---|---|
| id | AutoField | Identificador do cliente |
| nome | CharField | Nome do cliente |
| cpf | CharField | CPF do cliente |
| email | EmailField | E-mail do cliente |
| telefone | CharField | Telefone do cliente |
| criado_em | DateTimeField | Data de cadastro |

Os campos `cpf` e `email` possuem restrição `unique=True`, impedindo valores duplicados.

O CPF também passa por validação para aceitar somente 11 dígitos numéricos.

### Encomenda

| Campo | Tipo | Descrição |
|---|---|---|
| id | AutoField | Identificador da encomenda |
| codigo | CharField | Código da encomenda |
| cliente | ForeignKey | Cliente relacionado |
| arranjo | ForeignKey | Arranjo encomendado |
| quantidade | PositiveIntegerField | Quantidade encomendada |
| data_entrega | DateField | Data prevista para entrega |
| endereco_entrega | CharField | Endereço de entrega |
| status | CharField | Situação da encomenda |
| criado_em | DateTimeField | Data de criação |

O campo `codigo` possui restrição `unique=True`, impedindo códigos duplicados.

O campo `status` possui as opções: `pendente`, `entregue` e `cancelada`.

O campo `valor_total` é calculado pelo serializer com base no preço do arranjo multiplicado pela quantidade. Ele é retornado pela API, mas não é uma coluna armazenada na tabela.

## 2.3 Relacionamentos e regras de exclusão

| Relacionamento | Tipo | on_delete | Justificativa |
|---|---|---|---|
| Flor → Arranjo | 1:N | SET_NULL | Permite excluir uma flor sem excluir os arranjos relacionados. A referência à flor é definida como nula. |
| Cliente → Encomenda | 1:N | PROTECT | Impede excluir um cliente que possua encomendas vinculadas, preservando o histórico. |
| Arranjo → Encomenda | 1:N | PROTECT | Impede excluir um arranjo que esteja relacionado a encomendas, preservando os registros. |

O relacionamento entre Flor e Arranjo é opcional, pois o campo `flor` aceita valor nulo.

Os relacionamentos entre Cliente e Encomenda e entre Arranjo e Encomenda são obrigatórios.

Quando uma exclusão é impedida por `PROTECT`, a API retorna o status HTTP `409 Conflict`, com uma mensagem informando que o registro está em uso.

# 3. Endpoints da API

Endereço base:

`http://127.0.0.1:8000/api/`

As entidades possuem operações de cadastro, consulta, atualização e exclusão por meio dos métodos HTTP.

## 3.1 Arranjos

| Método | Rota | Descrição | Status esperado |
|---|---|---|---|
| GET | `/api/arranjos/` | Lista os arranjos | 200 |
| POST | `/api/arranjos/` | Cadastra um arranjo | 201 |
| GET | `/api/arranjos/{id}/` | Consulta um arranjo | 200 |
| PUT | `/api/arranjos/{id}/` | Atualiza todos os dados | 200 |
| PATCH | `/api/arranjos/{id}/` | Atualiza parcialmente | 200 |
| DELETE | `/api/arranjos/{id}/` | Exclui um arranjo | 204 |
| POST | `/api/arranjos/{id}/encomendar/` | Realiza a baixa de uma unidade do estoque | 200 |
| GET | `/api/arranjos/resumo/` | Exibe o resumo do estoque | 200 |

### Filtros de arranjos

| Parâmetro | Exemplo | Descrição |
|---|---|---|
| ocasiao | `?ocasiao=casamento` | Filtra pela ocasião |
| disponivel | `?disponivel=true` | Exibe arranjos disponíveis |
| disponivel | `?disponivel=false` | Exibe arranjos indisponíveis |
| flor | `?flor=1` | Filtra pela flor relacionada |

Os filtros podem ser combinados.

Exemplo:

`GET /api/arranjos/?ocasiao=casamento&disponivel=true&flor=1`

### Exemplo de cadastro de arranjo com chave estrangeira

Método: `POST`

Rota: `/api/arranjos/`

```json
{
    "nome": "Buque de Rosas Vermelhas",
    "tipo_flor": "Rosa",
    "ocasiao": "aniversario",
    "preco": "149.90",
    "estoque": 2,
    "disponivel": true,
    "flor": 1
}
```

O campo `flor` recebe o ID de uma flor já cadastrada. Ele é opcional, mas, quando informado, precisa corresponder a uma flor existente.

## 3.2 Flores

| Método | Rota | Descrição | Status esperado |
|---|---|---|---|
| GET | `/api/flores/` | Lista as flores | 200 |
| POST | `/api/flores/` | Cadastra uma flor | 201 |
| GET | `/api/flores/{id}/` | Consulta uma flor | 200 |
| PUT | `/api/flores/{id}/` | Atualiza uma flor | 200 |
| PATCH | `/api/flores/{id}/` | Atualiza parcialmente uma flor | 200 |
| DELETE | `/api/flores/{id}/` | Exclui uma flor | 204 |

### Exemplo de cadastro de flor

Método: `POST`

Rota: `/api/flores/`

```json
{
    "nome": "Rosa",
    "cor": "Vermelha",
    "preco_unitario": "8.50",
    "ativa": true
}
```

O nome da flor não pode ser repetido e o preço unitário deve ser maior que zero.

## 3.3 Clientes

| Método | Rota | Descrição | Status esperado |
|---|---|---|---|
| GET | `/api/clientes/` | Lista os clientes | 200 |
| POST | `/api/clientes/` | Cadastra um cliente | 201 |
| GET | `/api/clientes/{id}/` | Consulta um cliente | 200 |
| PUT | `/api/clientes/{id}/` | Atualiza um cliente | 200 |
| PATCH | `/api/clientes/{id}/` | Atualiza parcialmente um cliente | 200 |
| DELETE | `/api/clientes/{id}/` | Exclui um cliente | 204 |

### Exemplo de cadastro de cliente

Método: `POST`

Rota: `/api/clientes/`

```json
{
    "nome": "Maria Silva",
    "cpf": "12345678901",
    "email": "maria@email.com",
    "telefone": "999999999"
}
```

O CPF deve conter 11 dígitos numéricos. CPF e e-mail não podem ser repetidos.

## 3.4 Encomendas

| Método | Rota | Descrição | Status esperado |
|---|---|---|---|
| GET | `/api/encomendas/` | Lista as encomendas | 200 |
| POST | `/api/encomendas/` | Cadastra uma encomenda | 201 |
| GET | `/api/encomendas/{id}/` | Consulta uma encomenda | 200 |
| PUT | `/api/encomendas/{id}/` | Atualiza uma encomenda | 200 |
| PATCH | `/api/encomendas/{id}/` | Atualiza parcialmente uma encomenda | 200 |
| DELETE | `/api/encomendas/{id}/` | Exclui uma encomenda | 204 |

### Filtros de encomendas

| Parâmetro | Exemplo | Descrição |
|---|---|---|
| cliente | `?cliente=1` | Filtra pelo ID do cliente |
| arranjo | `?arranjo=1` | Filtra pelo ID do arranjo |
| status | `?status=pendente` | Filtra pela situação da encomenda |

Os filtros podem ser combinados.

Exemplo:

`GET /api/encomendas/?cliente=1&status=pendente`

### Exemplo de cadastro de encomenda

Método: `POST`

Rota: `/api/encomendas/`

```json
{
    "codigo": "ENC001",
    "cliente": 1,
    "arranjo": 1,
    "quantidade": 2,
    "data_entrega": "2026-12-20",
    "endereco_entrega": "Rua das Flores, 100",
    "status": "pendente"
}
```

Os campos `cliente` e `arranjo` recebem os IDs de registros já cadastrados.

A resposta da API também apresenta o campo calculado `valor_total`, que corresponde ao preço do arranjo multiplicado pela quantidade.

# 4. Validações e respostas HTTP

A API utiliza códigos de status HTTP para informar o resultado das operações.

| Código | Significado | Situação |
|---|---|---|
| 200 | OK | Consulta ou atualização realizada com sucesso |
| 201 | Created | Registro criado com sucesso |
| 204 | No Content | Registro excluído com sucesso |
| 400 | Bad Request | Dados inválidos ou relacionamento informado incorretamente |
| 404 | Not Found | Registro não encontrado |
| 405 | Method Not Allowed | Método HTTP não permitido na rota |
| 409 | Conflict | Operação não permitida por conflito ou falta de estoque |

Entre as validações implementadas estão:

- Preço do arranjo maior que zero.
- Estoque do arranjo não negativo.
- Preço unitário da flor maior que zero.
- CPF com 11 dígitos numéricos.
- CPF, e-mail, nome da flor e código da encomenda únicos.
- Quantidade da encomenda maior que zero.
- Verificação da existência dos registros relacionados por chave estrangeira.
- Proteção contra exclusão de clientes e arranjos que estejam sendo utilizados por encomendas.
- Verificação de estoque disponível antes de realizar uma encomenda.

# 5. Administração do sistema

As quatro entidades foram registradas no painel administrativo do Django:

- Arranjo
- Flor
- Cliente
- Encomenda

O painel administrativo permite visualizar, pesquisar e filtrar os registros por meio das configurações de `list_display`, `list_filter` e `search_fields`.

Para acessar:

`http://127.0.0.1:8000/admin/`

É necessário utilizar o superusuário criado durante a instalação.

# 6. Testes automatizados

Os testes automatizados verificam o funcionamento das operações da API, as validações, os filtros e os relacionamentos entre as entidades.

Na execução registrada pela equipe na Parte 2, foram encontrados os seguintes resultados:

- 32 testes executados.
- 32 testes aprovados.
- Nenhuma falha.

Comando utilizado:

```bash
python manage.py test -v 2
```

Os testes contemplam:

- Cadastro, listagem, consulta, atualização e exclusão de arranjos.
- Filtros por ocasião, disponibilidade e flor.
- Resumo do estoque.
- Operação de encomendar e validação de estoque.
- Cadastro e gerenciamento de flores.
- Cadastro e gerenciamento de clientes.
- Cadastro e gerenciamento de encomendas.
- Validação de chaves estrangeiras.
- Proteção de exclusão com `PROTECT`.
- Respostas HTTP para operações válidas e inválidas.

# 7. Evidências

As evidências dos testes e da execução do banco de dados são organizadas na pasta `docs/prints/`.

Os registros incluem:

- Testes automatizados.
- Requisições e respostas da API.
- Tabelas do banco de dados visualizadas no DBeaver.
- Diagrama do banco de dados no DBeaver.

### 7.1 Tabela Arranjo

![Estrutura da tabela Arranjo](docs/prints/dbeaver_arranjo.jpeg)

### 7.2 Tabela Flor

![Estrutura da tabela Flor](docs/prints/dbeaver_flor.jpeg)

### 7.3 Tabela Cliente

![Estrutura da tabela Cliente](docs/prints/dbeaver_cliente.jpeg)

### 7.4 Tabela Encomenda

![Estrutura da tabela Encomenda](docs/prints/dbeaver_encomenda.jpeg)

### 7.5 Diagrama do banco de dados

![Diagrama de relacionamentos](docs/prints/dbeaver_diagrama.jpeg)

### 7.6 Testes automatizados

![Resultado dos testes automatizados](docs/prints/testes_automatizados_parte2.jpeg)

# 8. Arquivos importantes do projeto

| Arquivo ou pasta | Finalidade |
|---|---|
| `arranjos/models.py` | Definição das entidades e relacionamentos |
| `arranjos/serializers.py` | Serialização e validação dos dados |
| `arranjos/views.py` | Lógica das operações da API |
| `arranjos/urls.py` | Registro das rotas |
| `arranjos/tests.py` | Testes automatizados |
| `arranjos/admin.py` | Configuração do painel administrativo |
| `arranjos/migrations/` | Migrações do banco de dados |
| `config/settings.py` | Configurações do Django e conexão com MySQL |
| `docker-compose.yml` | Configuração do container MySQL |
| `.env.example` | Modelo das variáveis de ambiente |
| `docs/diagrama_er.md` | Diagrama Entidade-Relacionamento |
| `docs/prints/` | Evidências do projeto |
| `.gitignore` | Arquivos e pastas ignorados pelo Git |

## Observações de segurança

- Não compartilhar o arquivo `.env`.
- Não enviar senhas reais para o GitHub.
- Não versionar a pasta `venv/`.
- Não versionar o arquivo `db.sqlite3`.
- A aplicação utiliza um usuário próprio do MySQL, diferente do usuário `root`.

---