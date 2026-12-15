# Diagrama ER

```mermaid
erDiagram
    FLOR o|--o{ ARRANJO : "flor (SET_NULL)"
    CLIENTE ||--o{ ENCOMENDA : "cliente (PROTECT)"
    ARRANJO ||--o{ ENCOMENDA : "arranjo (PROTECT)"

    FLOR {
        string nome UK
        string cor
        decimal preco_unitario
        bool ativa
    }
    ARRANJO {
        string nome
        string tipo_flor
        string ocasiao
        decimal preco
        int estoque
        bool disponivel
    }
    CLIENTE {
        string nome
        string cpf UK
        string email UK
        string telefone
    }
    ENCOMENDA {
        string codigo UK
        int quantidade
        date data_entrega
        string endereco_entrega
        string status
    }
```