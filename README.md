# Olist Analytics — Engenharia de Dados e BI com dbt, DuckDB e Streamlit

Pipeline analítico *end-to-end* desenvolvido sobre o dataset público de e-commerce brasileiro da **Olist**. O projeto transforma dados brutos transacionais em um **Data Warehouse analítico local (DuckDB)** modelado em camadas via **dbt Core** e consumido por um **Dashboard Executivo interativo em Streamlit + Plotly** com design moderno e formatação numérica no padrão brasileiro (PT-BR).

---

## 1. Contexto e Perguntas de Negócio

A Olist conecta pequenos e médios lojistas aos maiores marketplaces do Brasil. Dados brutos de e-commerce costumam estar espalhados em múltiplas tabelas normalizadas (pedidos, itens, pagamentos, avaliações, clientes, produtos e vendedores), dificultando análises rápidas.

Este projeto consolida e modela esses dados para responder a perguntas estratégicas em cinco frentes:

* **Executivo / Receita:** Qual é a evolução mensal do faturamento, o ticket médio, os meios de pagamento predominantes e os estados com maior volume de vendas?
* **Logística & SLA:** Qual é o tempo médio real de entrega frente ao prazo prometido? Quais estados sofrem mais com atrasos e qual o impacto direto do atraso na nota de avaliação do cliente?
* **Comercial:** Quais categorias concentram a maior fatia da receita? Qual o peso do frete sobre o valor bruto vendido e onde estão concentrados os vendedores?
* **Clientes & Retenção (RFM):** Qual é a taxa de recompra e o LTV médio? Como a base de clientes se distribui em segmentos de Recência, Frequência e Valor Monetário?
* **Performance de Vendedores:** Quem são os principais *sellers* em faturamento e como o SLA de entrega de cada lojista afeta sua reputação?

---

## 2. Arquitetura e Fluxo de Dados

O pipeline segue o padrão de modelagem em camadas (*Medallion / Modern Data Stack*) rodando 100% localmente, sem custos de infraestrutura em nuvem:

```text
┌─────────────────────────┐
│   Arquivos CSV (Raw)    │  data/raw/*.csv
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    DuckDB (Storage)     │  data/olist.duckdb
└───────────┬─────────────┘
            ▼
┌─────────────────────────────────────────────────────────┐
│                 dbt Core (olist_analytics/)             │
│                                                         │
│  1. Staging (stg_*)                                     │
│     • Padronização de nomes, tipos de dados e limpeza   │
│                                                         │
│  2. Intermediate (int_*)                                │
│     • Regras de negócio, agregações de pagamento,       │
│       cálculo de RFM, SLA de sellers e categorias       │
│                                                         │
│  3. Marts (fct_* e dim_*)                               │
│     • Modelo Estrela otimizado para leitura analítica   │
└───────────┬─────────────────────────────────────────────┘
            ▼
┌─────────────────────────┐
│  Streamlit + Plotly UI  │  dashboard/app.py + pages/
│  (Leitura read_only)    │  http://localhost:8501
└─────────────────────────┘