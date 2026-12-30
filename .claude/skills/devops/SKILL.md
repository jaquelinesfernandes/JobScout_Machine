---
name: devops
description: Docker Compose, imagens, ambientes, CI e deploy na VPS Hostinger do JobScout Machine. Use ao alterar infraestrutura, diagnosticar containers ou preparar publicação.
---

# DevOps

## Serviços (`docker-compose.yml`)
`app` (8000), `celery-worker`, `celery-beat`, `flower` (5555), `postgres`, `redis`, `ollama` (11434).

```bash
cp .env.example .env    # preencher SECRET_KEY, DB_PASSWORD, FERNET_KEY
docker compose up -d --build
docker compose exec ollama ollama pull qwen2.5:7b
docker compose exec app alembic upgrade head
docker compose logs -f app celery-worker
```

## Pendências conhecidas (confira se ainda existem)
- Os navegadores do Playwright não são instalados na imagem.
- `alembic.ini` e `migrations/` entram na imagem, mas não são montados como volume.
- O volume `beatdata` monta `/app/beat`, mas o beat grava o agendamento em `/app`.

## Produção (VPS Hostinger)
- Arquivo separado (`docker-compose.prod.yml`): sem `--reload`, sem volumes de código, `DEBUG=false`.
- Traefik + Let's Encrypt na frente; só 80/443 públicas. Postgres, Redis, Ollama e Flower sem porta publicada.
- Imagem com usuário não-root, versões fixas (`ollama:latest` não), healthchecks e limite de memória.
- Conferir a RAM da VPS antes de rodar o Qwen 2.5 7B.
- Backup diário do banco, fora do servidor, e plano de rollback.

## CI
A cada push: `ruff check`, `mypy`, `pytest`, `docker build`.

Deploy, remoção de volumes (`down -v`) e mudanças na VPS exigem confirmação explícita.
