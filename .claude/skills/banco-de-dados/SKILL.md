---
name: banco-de-dados
description: Modelagem, migrações Alembic e consultas no PostgreSQL do JobScout Machine. Use ao criar ou alterar modelos, migrações, índices ou queries.
---

# Banco de dados

## Modelos (`app/models/`)
- Chave primária `UUID` com `default_factory=uuid4`.
- Dados semiestruturados em `JSONB` (`sa_column=Column(JSONB)`); o que for filtrado ou ordenado com frequência vira coluna.
- Toda tabela de dados de usuário tem `user_id` com FK e índice. `jobs` é a exceção (catálogo compartilhado).
- Modelo novo deve ser exportado em `app/models/__init__.py`, senão o Alembic não o enxerga.

## Migrações
- Esquema só muda por Alembic. Não use `create_db_and_tables()` fora de testes.
- Gerar e aplicar no container:
  ```bash
  docker compose exec app alembic revision --autogenerate -m "descricao"
  docker compose exec app alembic upgrade head
  ```
  `app/` e `migrations/` são montados, então o arquivo gerado aparece no host.
- Revise o arquivo gerado: enums do Postgres, colunas `NOT NULL` em tabela com dados e `downgrade`.
- Nunca edite migração já aplicada; crie outra.

## Regras de domínio
- `applications.history` é append-only. Ao atualizar, atribua uma lista nova (mutação no lugar do JSONB não é detectada).
- Máximo de 5 `resume_analyses` por currículo.
- `job_matches` expira em 48h (`expires_at`) e é refeito se o currículo mudar.
- Histórico com mais de 6 meses é apagado por `app/jobs/purge.py`.

## Convenções do esquema
- Datas são `timestamptz`: todo campo `datetime` novo usa `sa_type=DateTime(timezone=True)`.
- Únicos: `users.email`, `jobs.content_hash`, `(user_id, platform)` em `job_sources`, `(user_id, job_id, resume_id)` em `job_matches`.
- No `downgrade`, remover à mão os tipos enum criados.
- A política de exclusão (`ondelete`) nas FKs ainda não foi definida.

## Operação
Backup com `pg_dump`, restauração testada e expiração compatível com os 6 meses.
