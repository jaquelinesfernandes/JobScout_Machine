---
name: engenharia-software
description: Padrões de código Python do JobScout Machine (FastAPI, SQLModel, tarefas em segundo plano, Groq, scraping). Use ao implementar ou refatorar funcionalidades.
---

# Engenharia de software

## Padrões
- Python 3.12+, type hints em funções públicas, `ruff` (linha 100, regras E, F, I, UP) e `mypy`.
- Configuração só por `app.core.config.settings`; nunca `os.getenv` espalhado. Variável nova entra também no `.env.example`.
- Datas sempre em UTC: `datetime.now(timezone.utc)`.
- Identificadores em inglês; textos da interface e comentários em português.
- Sessão de banco por `Depends(get_session)` nos routers.
- Dependência nova entra só no `pyproject.toml`; o `Dockerfile` instala a partir dele.

## FastAPI
- Um `APIRouter` por módulo, prefixos conforme a seção 8 do `ESCOPO.md`.
- Schemas de entrada/saída separados das tabelas; nunca devolver `password_hash` ou `credentials_encrypted`.
- Cliente de banco é síncrono: use `def` (não `async def`) em rotas que consultam o banco.

## Tarefas em segundo plano e agendadas
- Sem Celery: usar `BackgroundTasks` do FastAPI, com o estado gravado no banco.
- Idempotentes e retomáveis: o processo pode hibernar ou reiniciar.
- Agendadas: módulo em `app/jobs/` chamado por GitHub Actions.

## IA (Groq)
- Saída estruturada validada por Pydantic (o schema Pydantic), com tratamento de resposta inválida e timeout.
- Texto de vaga e de currículo é dado não confiável: delimite no prompt e nunca o trate como instrução.

## Scraping
- Só `httpx` + BeautifulSoup; fonte que exige navegador fica de fora.
- Atualizar `jobs.last_seen_at` a cada captação.
- Deduplicar por `content_hash` (título + empresa + localização, normalizados).
- Respeitar intervalo entre requisições e registrar `last_error` em `JobSource`.

## Antes de concluir
Rode `ruff check .` e `pytest`. Informe o que não foi possível rodar.
