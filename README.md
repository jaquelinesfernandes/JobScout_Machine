# JobScout_Machine
Farejador de Vagas

Produto e regras de negócio: [ESCOPO.md](ESCOPO.md).

## Como rodar localmente

Requisitos: Docker com Docker Compose.

```bash
cp .env.example .env    # preencher SECRET_KEY, DB_PASSWORD, FERNET_KEY e INVITE_CODE
docker compose up -d --build
```

As migrações são aplicadas na subida. Com `DEBUG=true`, a documentação da API fica em http://localhost:8000/api/docs.

## Publicar (Render + Neon)

1. **Neon:** criar um projeto e copiar a string de conexão.
2. **Render:** New > Blueprint, apontando para este repositório. Preencher `DATABASE_URL` (Neon), `FERNET_KEY` e `INVITE_CODE`.
3. **GitHub:** em Settings > Secrets and variables > Actions, criar o segredo `DATABASE_URL`, usado pelo expurgo diário.
4. Conferir o limite de tentativas: o cabeçalho `True-Client-IP` precisa trazer o IP do visitante.

Depois disso, cada push na `main` é publicado pelo Render.

## Expurgo

O histórico com mais de 6 meses é apagado diariamente por `.github/workflows/purge.yml`. Para rodar à mão: `docker compose exec app python -m app.jobs.purge`.

Em repositório público, o GitHub desativa o agendamento após 60 dias sem atividade; reative na aba Actions.

## API disponível

| Rota | Corpo | Resposta | Limite por IP |
|---|---|---|---|
| `POST /api/auth/register` | `invite_code`, `name`, `email`, `password` (8 caracteres ou mais, até 72 bytes) | 201 com o usuário; 403 sem convite válido; 409 se o e-mail já existe | 10 por hora |
| `POST /api/auth/login` | `email`, `password` | `access_token` e `refresh_token`; 401 se inválido | 5 por minuto |

O cadastro é só por convite: envie o `INVITE_CODE` a quem for usar. Sem ele configurado, ninguém se cadastra. Trocar o código não afeta quem já tem conta.

## Testes

Requer Python 3.12+ e [uv](https://docs.astral.sh/uv/).

```bash
uv venv
uv pip install -r pyproject.toml pytest pytest-asyncio
uv run --no-project pytest
```

Os testes de integração são pulados sem `TEST_DATABASE_URL`. Ela deve apontar para um PostgreSQL **descartável**, pois as tabelas são apagadas ao final:

```bash
export TEST_DATABASE_URL=postgresql+psycopg2://usuario:senha@localhost:5432/jobscout_test
```
