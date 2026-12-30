# Arquitetura — monólito enxuto e gratuito

**Status (30/12/2026):** adotada a opção A (Render + Neon + Groq). Serviços enxugados e expurgo implementado; a integração com a Groq ainda não existe e nada foi publicado.
Limites de provedores pesquisados em 30/12/2026, em boa parte em fontes de terceiros: confirmar na página oficial antes de decidir.

## Restrições
Aplicação web, hospedagem gratuita, pouca coisa para manter e histórico apagado após 6 meses.

**Público:** a autora e pessoas próximas, poucas contas, por convite. Isso torna a hibernação e os limites gratuitos mais toleráveis, mas há dados pessoais de terceiros: cada pessoa precisa saber para onde o currículo é enviado e poder excluir a conta.

## Ponto de partida
O projeto previa 7 serviços: app, worker, beat, Flower, PostgreSQL, Redis e Ollama. Não cabem em um plano gratuito comum, e o modelo Qwen 2.5 7B precisa de vários GB de RAM.

## Desenho adotado: um processo e um banco

```mermaid
flowchart LR
    U[Navegador] --> A["App FastAPI<br/>Jinja2 + HTMX"]
    A --> D[(PostgreSQL)]
    A --> L[API de LLM]
    C["Agendador diário"] --> J["Comando: captar e expurgar"]
    J --> D
```

| Antes | Agora |
|---|---|
| Celery worker + Redis | tarefas curtas em segundo plano no próprio app; estado gravado no banco para retomar |
| Celery beat | agendador externo chamando um comando |
| Flower | registros (logs) do provedor |
| Redis no limite de tentativas | memória (`RATE_LIMIT_STORAGE_URL=memory://`, já suportado) |
| Playwright e pandas | remover; só fontes que funcionam com `httpx` |
| Ollama local | depende da opção abaixo |

## Onde hospedar

| | A — Plataforma gerenciada | B — Máquina virtual gratuita |
|---|---|---|
| Composição | Render (app) + Neon (banco) + Groq (IA) + GitHub Actions (agenda) | Oracle Cloud Always Free com tudo dentro |
| Recursos | 512 MB, 0,1 CPU | 2 OCPU ARM, 12 GB (era o dobro até 2026) |
| IA | externa | local, mantendo os dados em casa |
| Operação | quase nenhuma | sistema, HTTPS, backup e atualizações por sua conta |
| Riscos | hiberna após 15 min; currículo sai para terceiro | cadastro pode ser recusado; máquina ociosa pode ser recolhida; limites já foram cortados sem aviso |

Sobre os serviços:
- **Render:** o PostgreSQL gratuito dele expira em 30 dias; por isso o banco fica fora.
- **Neon:** as fontes divergem entre 0,5 GB e 1 GB por projeto; o banco pausa quando ocioso.
- **Supabase:** alternativa de banco, mas pausa o projeto após 7 dias sem atividade.
- **Groq:** declara não treinar com os dados. O plano gratuito do Gemini usa o conteúdo para melhorar produtos, então não serve para currículos.
- **GitHub Actions:** em repositório público, o agendamento é desativado após 60 dias sem atividade.

**Recomendação:** opção A, pela simplicidade, **se** você aceitar que o texto do currículo seja enviado a um serviço externo (com aviso na tela e sem nome nem contatos no envio). Se os dados não puderem sair, opção B, testando antes um modelo menor: não medi o tempo de um modelo 7B nessa máquina.

Isso revê duas decisões anteriores: IA local com Ollama e produção em VPS Hostinger (paga).

## Opções de IA gratuita

| Opção | Dados saem de casa? | Treina com os dados? | Limite gratuito |
|---|---|---|---|
| Groq | sim | declara que não | por minuto e por dia; fontes divergem |
| Cloudflare Workers AI | sim | declara que não | 10.000 "neurons" por dia |
| Mistral | sim | pode, salvo se desativado | a confirmar; há relato de que o plano gratuito deixou de incluir API |
| Gemini | sim | sim | descartado para currículos |
| OpenRouter (modelos `:free`) | sim | vários provedores podem | 50 pedidos por dia; descartado |
| Ollama no seu computador | **não** | não | só processa com o computador ligado |
| Sem IA (comparação de palavras-chave) | não | não | sem limite; match simples, sem sugestões |

Com Ollama no computador, o app fica na nuvem e grava o pedido no banco; um programa no computador busca os pendentes, processa e devolve o resultado. Os dados continuam passando pelo banco na nuvem, mas não vão para um provedor de IA.

## Expurgo após 6 meses

Implementado em `app/jobs/purge.py` e agendado em `.github/workflows/purge.yml`. Roda em uma transação, nesta ordem: matches, candidaturas (pela última mudança de status) e vagas sem uso (pela última vez vistas, `jobs.last_seen_at`).

A implementar junto das próximas funcionalidades:
- A captação deve atualizar `jobs.last_seen_at`.
- Toda mudança de status deve preencher `applications.updated_at`.
- O disco do Render é temporário: extrair o texto do PDF e descartar o arquivo.

## O prazo sozinho pode não bastar
Estimativa, supondo cerca de 8 KB por vaga com índices:

| Vagas novas por dia | Acumulado em 6 meses |
|---|---|
| 50 | ~70 MB |
| 100 | ~150 MB |
| 500 | ~700 MB |

Com muitas fontes, o banco gratuito enche antes. Opções: expirar em 30 dias as vagas sem candidatura, cortar descrições longas, não guardar vagas com match muito baixo e alertar em 80% do limite.

## Para decidirmos
1. A hibernação (primeiro acesso lento) é aceitável?
2. Quantas vagas por dia você espera captar?
3. O repositório vai continuar público?

## Fontes
- [InfoQ: corte no plano gratuito da Oracle](https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/) · [documentação Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm)
- [Render: limites do plano gratuito](https://fastero.com/blog/render-free-tier)
- [Neon: planos gratuitos](https://neon.com/faqs/managed-postgres-databases-free-tier)
- [Supabase: pausa de projetos](https://www.productcompass.pm/p/supabase-project-paused)
- [LLMs gratuitos e uso de dados](https://www.experientiallabs.ai/blog/free-llm-api)
- [GitHub: desativação de workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)
- [Cloudflare Workers AI: plano gratuito](https://mvalentsev.github.io/awesome-free-ai-coding/providers/cloudflare-workers-ai/)
- [Mistral e uso de dados](https://www.shieldra.ai/ai-vendors/mistral-la-plateforme)
- [OpenRouter: modelos gratuitos](https://plan2api.com/openrouter-free-models)
