---
name: testes
description: Estratégia e padrões de testes com pytest no JobScout Machine. Use ao escrever testes, corrigir bugs ou validar uma funcionalidade.
---

# Testes

Já existem `tests/conftest.py` e testes em `tests/unit/`. Estrutura: `tests/unit/`, `tests/integration/`, `tests/fixtures/`.

## Regras
- Todo bug corrigido ganha um teste que falhava antes.
- `settings` é criado na importação: as variáveis de teste ficam no `tests/conftest.py`, definidas antes de importar `app`.
- Integração usa PostgreSQL de verdade (o projeto usa JSONB; SQLite não serve). Cada teste isolado por transação.
- Sem rede: Ollama simulado, scrapers testados com HTML salvo em `tests/fixtures/`.
- Celery: testar a função de serviço; a tarefa em modo eager.
- Só dados fictícios; nunca currículo real.

## Prioridades
1. Auth: registro, login, token expirado, refresh recusado como acesso, rate limit.
2. Isolamento: usuário A não lê, altera nem apaga dado de B.
3. Regras: transições de status, histórico append-only, deduplicação, faixas de score, limite de 5 análises.
4. Upload de PDF inválido ou grande demais.

```bash
pytest
pytest tests/unit -x
```

Ao relatar, informe o que passou, o que falhou (com a saída) e o que não foi executado.
