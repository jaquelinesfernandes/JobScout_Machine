---
name: web-design
description: Layout, responsividade, hierarquia visual e templates Jinja2/HTMX/Tailwind do JobScout Machine. Use ao montar páginas, layouts ou dashboards.
---

# Web design

Cores e componentes: skill `design-system`. Fluxos e acessibilidade: skill `ux-ui`.

## Estrutura
- `app/templates/base.html` com navegação e áreas de conteúdo; parciais HTMX em `partials/`.
- Arquivos estáticos em `static/` (descomentar o `app.mount` em `app/main.py`).
- Uma rota HTMX devolve o parcial; acesso direto devolve a página inteira.

## Layout
- Mobile primeiro, funcional a partir de 375px.
- Menu lateral no desktop, menu recolhido no celular.
- Listas de vagas em cards no celular e tabela no desktop.
- Uma ação primária por tela; título, filtros e conteúdo nessa ordem.

## Desempenho
- Páginas em menos de 500ms (p95): paginar listas e não chamar IA na renderização.
- Tailwind via CDN serve só para protótipo; antes de produção, gerar o CSS com o Tailwind CLI.

## Dashboard
Cartões com as taxas, funil de candidaturas com percentual por etapa e evolução semanal/mensal. Gráficos com rótulos e legendas legíveis.
