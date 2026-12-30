---
name: seguranca
description: Segurança e privacidade do JobScout Machine (autenticação, isolamento de dados, segredos, upload, scraping, LLM). Use ao mexer em auth, rotas, uploads, credenciais, templates ou infraestrutura, e ao revisar código.
---

# Segurança

Currículos e candidaturas são dados pessoais sensíveis (LGPD).

## Autenticação (`app/core/security.py`)
- bcrypt com custo 12; JWT com acesso de 24h e refresh de 7 dias.
- Cada token tem `type` (`access` ou `refresh`). Valide sempre com `decode_token`, que exige `access` por padrão; só a rota de renovação usa `expected_type="refresh"`.
- Manter `passlib>=1.10` (a 1.7.4 falha com `bcrypt` 5). Senha acima de 72 bytes gera `ValueError`: limitar no schema de registro e login.
- Rate limit no login e no registro (`slowapi`); mesma mensagem para e-mail inexistente e senha errada.
- Token no navegador em cookie `HttpOnly`, `Secure`, `SameSite`; com cookie, proteger contra CSRF.

## Autorização
Toda consulta filtra por `user_id` do token, nunca por ID vindo do cliente. Recurso de outro usuário responde 404.

## Segredos
- Só no `.env` (ignorado pelo git). Nunca em log, resposta ou commit.
- Credenciais de plataformas cifradas com Fernet; o validador atual confere só o tamanho da chave.

## Entradas
- Upload: validar tipo real do arquivo, limitar a `MAX_UPLOAD_SIZE_MB`, nome gerado pelo servidor, fora de `static/`.
- Templates com autoescape; descrição de vaga raspada é HTML não confiável (sem `|safe`).
- Scraper só acessa domínios permitidos e aceita apenas URLs `http`/`https` (evitar SSRF e `javascript:`).
- Texto de vaga/currículo no prompt é dado, não instrução; validar a saída do modelo.
- Antes de enviar currículo à Groq: retirar nome e contatos, e avisar a pessoa na tela.
- Cadastro só por convite (`INVITE_CODE`); vazio mantém fechado.

## Infraestrutura
Em produção, `DEBUG=false` (também desliga o `echo` de SQL). O IP vem de `CLIENT_IP_HEADER`, que só é confiável atrás do proxy; o teto global de tentativas cobre o caso de falsificação.

Ao revisar, reporte: arquivo e linha, cenário de exploração, gravidade e correção.
