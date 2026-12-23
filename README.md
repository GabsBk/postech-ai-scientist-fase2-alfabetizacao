# Pipeline híbrido para análise da alfabetização no Brasil

Tech Challenge, Fase 2 (POSTECH).

> **Status:** estrutura inicial. A pipeline ainda não foi implementada.

## Contexto

O projeto integra dados do Indicador Criança Alfabetizada (ponto de corte de 743 pontos na escala Saeb) e das metas nacionais, estaduais e municipais.

## Fonte de dados

[Base dos Dados](https://basedosdados.org/), dataset `br_inep_avaliacao_alfabetizacao`.

## Arquitetura planejada

Google Cloud, Medalhão (Bronze, Silver, Gold), ingestão batch e streaming.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `data/` | Amostras locais, não versionadas |
| `docs/` | Documentação, diagrama, custos e `evidencias/` |
| `notebooks/` | Exploração dos dados |
| `sql/` | Transformações `silver/` e `gold/` |
| `src/` | Ingestão `bronze/`, `streaming/`, `quality/`, `monitoring/` e configuração |
| `tests/` | Testes das transformações |
| `infra/` | Criação do ambiente no Google Cloud |

## Configuração

Copie `.env.example` para `.env`, preencha os valores e exporte as variáveis. Nunca versione credenciais.

```bash
pip install -r requirements.txt
```
