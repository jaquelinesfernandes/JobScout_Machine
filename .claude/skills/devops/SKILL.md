---
name: devops
description: Docker, Render, Neon, GitHub Actions e deploy do JobScout Machine. Use ao alterar infraestrutura, diagnosticar erros ou preparar publicação.
---

# DevOps

## Ambientes
| | Local | Produção |
|---|---|---|
| App | `docker-compose.yml` | Render, plano gratuito (`render.yaml`, `Dockerfile`) |
| Banco | container PostgreSQL | Neon (`DATABASE_URL`) |
| Agendamento | manual | `.github/workflows/purge.yml` |

```bash
cp .env.example .env
docker compose up -d --build
docker compose logs -f app
docker compose exec app python -m app.jobs.purge
```

## Cuidados
- A imagem roda `alembic upgrade head` antes de subir: migração precisa ser compatível e testada.
- Cada push na `main` é publicado pelo Render.
- Plano gratuito: 512 MB de RAM, um processo, hibernação e disco temporário (não guardar arquivos).
- O limite de tentativas fica em memória: só vale com um processo.
- Conferir no serviço publicado se `True-Client-IP` traz o IP do visitante.
- Em repositório público, o agendamento do GitHub para após 60 dias sem atividade.
- O Neon pausa quando ocioso; `/health` não consulta o banco de propósito.

## Ainda falta
CI com `ruff`, `pytest` e `docker build`; backup do banco, com expiração.

Deploy, remoção de volumes (`down -v`) e mudanças em produção exigem confirmação explícita.
