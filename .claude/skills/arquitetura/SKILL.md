---
name: arquitetura
description: Decisões de arquitetura do JobScout Machine. Use ao criar um módulo novo, decidir onde um código deve ficar, escolher dependência, desenhar fluxo assíncrono ou avaliar mudança estrutural.
---

# Arquitetura

Referências: `ESCOPO.md` (produto e regras de negócio).

## Decisões fixadas (não reabrir sem pedido)
- FastAPI (Python 3.12+), renderização no servidor com Jinja2 + HTMX + TailwindCSS. Sem SPA.
- PostgreSQL (Neon em produção) + SQLModel.
- IA pela API da Groq (decidido em 30/12/2026). A integração ainda não existe. Deixar o provedor trocável.
- Um único processo, sem Celery nem Redis. Produção no Render (gratuito); Docker Compose só no desenvolvimento.

## Camadas
| Pasta | Responsabilidade |
|---|---|
| `app/core/` | configuração, banco, segurança |
| `app/models/` | tabelas SQLModel |
| `app/api/` (a criar) | routers: validação, autenticação, resposta. Sem regra de negócio |
| `app/services/` (a criar) | regras de negócio, chamadas a LLM e scrapers |
| `app/jobs/` | comandos agendados (`python -m app.jobs.purge`) |
| `app/templates/`, `static/` (a criar) | interface |

Dependências apontam para dentro: `api`/`jobs` -> `services` -> `models`/`core`.

## Regras
- IA e scraping nunca dentro da requisição: rodar em segundo plano, gravar o estado no banco e acompanhar com polling HTMX. O app pode hibernar no meio; a tarefa precisa poder ser retomada.
- Histórico é apagado após 6 meses: toda tabela de histórico nova entra no expurgo.
- Um scraper por plataforma, com interface comum; a falha de um não derruba os outros.
- Toda consulta a dados de usuário filtra por `user_id`.
- Fora do escopo do MVP: ver seção 6 do `ESCOPO.md`.

## Antes de uma decisão nova
Diga qual problema do `ESCOPO.md` ela resolve, o que foi descartado e se cabe no plano gratuito. Registre em `docs/adr/NNN-titulo.md`.
