# Sistema de RH - Secretaria de Educação

Aplicação em Python (terminal) para gerenciamento básico de RH da Secretaria de Educação.

## Funcionalidades

- Cadastro de funcionários
- Listagem e busca por nome/CPF
- Registro e histórico de ocorrências (falta, licença, advertência etc.)
- Atualização de salário
- Persistência local com SQLite (`rh_secretaria.db`)

## Requisitos

- Python 3.9+

## Como executar

```bash
python3 app.py
```

## Estrutura de dados

O sistema cria automaticamente duas tabelas no SQLite:

- `funcionarios`
- `ocorrencias`

O arquivo de banco é criado no diretório do projeto, com o nome `rh_secretaria.db`.
