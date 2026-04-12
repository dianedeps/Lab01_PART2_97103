# Lab01_PART2_97103

## 1. Configuração do Ambiente

Repositório: `Lab01_PART2_97103`

Este projeto é uma evolução do Lab01-A, implementando um pipeline de dados end-to-end totalmente containerizado, incluindo:

* ingestão raw → silver
* carga silver → gold em PostgreSQL
* profiling de dados
* validação de qualidade com Great Expectations
* visualização com dashboard (Metabase)

### Ambiente local

Versão recomendada do Python: **3.10+**

Criar ambiente virtual:

```bash
python -m venv .venv
```

Ativar ambiente:

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instalar dependências:

```bash
pip install -r requirements.txt
```

---

## 2. Tecnologias Utilizadas

* Python
* Pandas
* PyArrow
* SQLAlchemy
* Psycopg
* PostgreSQL
* Docker
* Docker Compose
* Great Expectations
* Metabase
* KaggleHub
* Matplotlib

---

## 3. Estrutura do Projeto

```text
Lab01_PART2_97103/
├── .dockerignore
├── .env
├── .gitignore
├── compose.yaml
├── Dockerfile
├── pyproject.toml
├── requirements.txt
├── README.md
├── data/
│   ├── raw/
│   └── silver/
├── outputs/
│   ├── profiling_raw/
│   └── gx/
├── notebooks/
│   ├── 01_kaggle_download.ipynb
│   ├── 02_raw_data_profiling.ipynb
│   ├── 03_raw_to_silver_ingestion.ipynb
│   └── 04_silver_to_gold_ingestion.ipynb
└── src/
    ├── main.py
    ├── db/
    │   ├── create_tables.py
    │   ├── ddl_catalog.py
    │   └── postgres_client.py
    ├── ingestion/
    │   ├── download_kaggle_dataset.py
    │   ├── raw_to_silver_ingestion.py
    │   └── silver_to_gold_loader.py
    └── profiling/
        ├── raw_data_profiler.py
        └── data_quality_validator.py
```

---

## 4. Fonte de Dados

O projeto utiliza o dataset público do Kaggle:

* `mos3santos/quantitativo-de-acidentes-de-trnsito-no-brasil`

Os dados são baixados para a pasta `data/raw` e processados ao longo das camadas do pipeline.

---

## 5. Arquitetura da Solução

```mermaid
flowchart LR
    A[Kaggle Dataset] --> B[Raw CSV]
    B --> C[Profiling]
    B --> D[Great Expectations]
    B --> E[Raw → Silver]
    E --> F[Silver Parquet]
    F --> G[Silver → Gold]
    G --> H[PostgreSQL]
    H --> I[Metabase Dashboard]
```

---

## 6. Fluxo do Pipeline

O pipeline principal está implementado em `src/main.py` e segue os passos:

1. Download do dataset do Kaggle
2. Profiling dos dados raw
3. Validação com Great Expectations
4. Ingestão raw → silver
5. Criação das tabelas no PostgreSQL
6. Carga da camada gold
7. Exposição para dashboard

---

## 7. Docker

### Subir os containers

```bash
docker compose up --build
```

Isso irá iniciar:

* PostgreSQL
* Pipeline Python
* Metabase

---

### Executar o pipeline

```bash
docker compose run --rm pipeline python src/main.py
```

---

## 8. Criação do Schema no PostgreSQL

O schema está definido em:

* `src/db/ddl_catalog.py`

Executar manualmente:

```bash
docker compose run --rm pipeline python src/db/create_tables.py
```

---

## 9. Validação de Dados (Great Expectations)

Implementado em:

* `src/profiling/data_quality_validator.py`

A validação ocorre sobre a camada raw e gera:

* arquivos JSON
* relatórios HTML
* estrutura de Data Docs

### Executar validação

```bash
docker compose run --rm pipeline python src/main.py
```

### Saídas

* `outputs/gx/`

---

## 10. Profiling de Dados Raw

Implementado em:

* `src/profiling/raw_data_profiler.py`

Gera:

* análise de nulos
* tipos de colunas
* estatísticas descritivas
* resumo consolidado

Saída:

* `outputs/profiling_raw/`

---

## 11. Camadas de Dados

### Raw → Silver

Responsável por:

* leitura dos CSVs
* padronização de campos
* adição de colunas de controle
* agrupamento por domínio
* gravação em Parquet

Arquivo:

* `src/ingestion/raw_to_silver_ingestion.py`

---

### Silver → Gold

Responsável por:

* leitura dos Parquets
* construção de dimensões e fatos
* carga no PostgreSQL via COPY

Arquivo:

* `src/ingestion/silver_to_gold_loader.py`

---

## 12. Dashboard (Metabase)

### Acesso

Após subir os containers:

```text
http://localhost:3000
```

---

### Conexão com o banco

Configuração:

* Host: `postgres`
* Porta: `5432`
* Database: `lab01`
* Usuário: `postgres`
* Senha: `root`
* Schema: `public`

---

### Visualizações sugeridas

1. Acidentes por UF
2. Óbitos por mês
3. Acidentes por fase do dia
4. Municípios com mais óbitos
5. Veículos por tipo

---

## 13. Como Reproduzir o Projeto

1. Clonar o repositório
2. Criar ambiente virtual
3. Instalar dependências
4. Configurar `.env`
5. Executar:

```bash
docker compose up --build
```

6. Rodar pipeline:

```bash
docker compose run --rm pipeline python src/main.py
```

7. Acessar Metabase:

```text
http://localhost:3000
```

8. Conectar ao PostgreSQL e montar o dashboard

---

## 14. Entregáveis do Lab01-B

Este projeto atende aos requisitos:

* repositório estruturado
* ambiente virtual isolado
* PostgreSQL em Docker
* pipeline containerizado
* comunicação entre containers
* validação com Great Expectations
* geração de evidências (HTML)
* dashboard em ferramenta open-source
* documentação completa no README
