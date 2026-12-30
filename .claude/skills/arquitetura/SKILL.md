---
name: arquitetura
description: Decisões de arquitetura do JobScout Machine. Use ao criar um módulo novo, decidir onde um código deve ficar, escolher dependência, desenhar fluxo assíncrono ou avaliar mudança estrutural.
---

# Arquitetura

Referências: `ESCOPO.md` (produto e regras de negócio).

## Decisões fixadas (não reabrir sem pedido)
- FastAPI (Python 3.12+), renderização no servidor com Jinja2 + HTMX + TailwindCSS. Sem SPA.
- PostgreSQL 16 + SQLModel.
- IA pela API da Groq (decidido em 30/12/2026). O código ainda tem configuração e serviço do Ollama, a substituir. Deixar o provedor trocável.
- Celery + Redis para tudo que é lento. Docker Compose; produção em VPS Hostinger com Traefik.

## Camadas
| Pasta | Responsabilidade |
|---|---|
| `app/core/` | configuração, banco, segurança |
| `app/models/` | tabelas SQLModel |
| `app/api/` (a criar) | routers: validação, autenticação, resposta. Sem regra de negócio |
| `app/services/` (a criar) | regras de negócio, chamadas a LLM e scrapers |
| `app/tasks/` | tarefas Celery finas que chamam os services |
| `app/templates/`, `static/` (a criar) | interface |

Dependências apontam para dentro: `api`/`tasks` -> `services` -> `models`/`core`.

## Regras
- Nenhuma chamada de IA ou scraping dentro de uma requisição HTTP: enfileirar e mostrar estado com polling HTMX.
- Filas: `default` (currículo), `matching`, `scraping`. O roteamento depende do nome do módulo em `app/tasks/`.
- Um scraper por plataforma, com interface comum; a falha de um não derruba os outros.
- Toda consulta a dados de usuário filtra por `user_id`.
- Fora do escopo do MVP: ver seção 6 do `ESCOPO.md`.

## Antes de uma decisão nova
Diga qual problema do `ESCOPO.md` ela resolve, o que foi descartado e o custo de operar em um único nó. Registre em `docs/adr/NNN-titulo.md`.
