---
name: documentacao
description: Como documentar o JobScout Machine (README, escopo, decisões, API, changelog). Use ao criar ou atualizar documentação ou ao concluir uma funcionalidade.
---

# Documentação

Português do Brasil, curta e verificável. Documentar só o que existe; o que é plano deve ser marcado como plano.

| Arquivo | Conteúdo |
|---|---|
| `README.md` | o que é, requisitos, como rodar, como testar |
| `ESCOPO.md` | telas, campos e regras de negócio |
| `docs/produto.md`, `docs/jobscout.prd` | visão do produto e requisitos |
| `docs/arquitetura.md` | discussão de arquitetura |
| `.env.example` | toda variável, com comentário |
| `docs/adr/` | decisões de arquitetura: contexto, decisão, consequências |
| `CHANGELOG.md` | mudanças visíveis ao usuário |

## Ao concluir uma mudança
- Mudou regra ou endpoint: atualizar `ESCOPO.md`.
- Mudou instalação, comando ou variável: atualizar `README.md` e `.env.example`.
- Mudou padrão descrito em uma skill de `.claude/skills/`: atualizar a skill.
- Rotas com `summary` e docstring para o OpenAPI (`/api/docs`, só com `DEBUG=true`).

Testar os comandos antes de publicá-los.
