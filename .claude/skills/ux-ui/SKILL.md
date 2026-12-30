---
name: ux-ui
description: Fluxos, usabilidade, textos de interface e acessibilidade do JobScout Machine. Use ao desenhar ou revisar uma tela ou jornada do usuário.
---

# UX/UI

Usuário: profissional em busca ativa de emprego. Fluxo principal: cadastro -> currículo -> análise -> fontes e filtros -> vagas com score -> candidatura -> acompanhamento -> métricas.

## Para cada tela
1. Qual decisão a pessoa toma aqui? Essa ação é a principal e a mais visível.
2. Projetar os estados: vazio, processando, sucesso, erro e sem permissão.
3. Estado vazio diz o próximo passo ("Cadastre seu currículo para ver o match").

## Regras
- IA e scraping demoram (até 60s por currículo, 30s por vaga): mostrar progresso com polling HTMX e permitir sair da tela.
- Dados importados do PDF são sempre revisados pela pessoa antes de salvar.
- Sugestões de IA são propostas: nunca sobrescrever o currículo sem aceite.
- Confirmar ações destrutivas. Não apagar o que foi digitado quando houver erro.
- Negativas são um assunto sensível: tom respeitoso e orientado à próxima ação.
- Textos em português do Brasil, diretos, sem jargão técnico.

## Acessibilidade (WCAG 2.1 AA)
Navegação por teclado, foco visível, rótulos em todos os campos, contraste 4,5:1, `aria-live` nas áreas atualizadas por HTMX e informação nunca só por cor.
