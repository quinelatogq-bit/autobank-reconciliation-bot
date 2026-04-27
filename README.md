# AutoBank Reconciliation Bot

Sistema backend de automação para conciliação bancária, desenvolvido com Python, FastAPI, Pandas, PostgreSQL e Docker.

O projeto permite enviar arquivos CSV com transações bancárias, processar os dados automaticamente, identificar divergências, salvar os resultados no banco de dados e gerar um relatório em CSV para download.

## Objetivo do projeto

O objetivo do AutoBank Reconciliation Bot é automatizar o processo de conciliação financeira, reduzindo trabalho manual, erros humanos e tempo gasto na conferência de transações.

Esse tipo de solução pode ser aplicado em empresas, fintechs, escritórios financeiros, áreas administrativas e sistemas internos que precisam comparar dados bancários com registros internos.

## Funcionalidades

- Upload de arquivos CSV
- Leitura e processamento de transações com Pandas
- Identificação de status de conciliação
- Persistência dos resultados no PostgreSQL
- API REST com FastAPI
- Documentação automática via Swagger
- Consulta de resultados por status
- Limpeza do histórico de conciliações
- Download do relatório final em CSV
- Ambiente com Docker Compose

## Tecnologias utilizadas

- Python
- FastAPI
- Pandas
- PostgreSQL
- SQLAlchemy
- Docker
- Docker Compose
- Uvicorn
- Swagger
- Git e GitHub

## Estrutura do projeto

```bash
autobank-reconciliation-bot/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── services/
│   └── routers/
├── docker-compose.yml
├── requirements.txt
├── README.md
└── ...
