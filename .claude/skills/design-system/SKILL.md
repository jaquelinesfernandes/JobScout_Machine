---
name: design-system
description: Tokens e componentes reutilizáveis da interface do JobScout Machine (Tailwind + Jinja2). Use ao criar ou alterar botões, badges, cards, formulários, tabelas ou cores.
---

# Design system

Componentes são macros ou parciais Jinja2 em `app/templates/components/` (a criar). Antes de escrever marcação nova, procure um componente existente.

## Tokens (proposta inicial)
| Papel | Tailwind |
|---|---|
| Primária | `indigo-600`, hover `indigo-700` |
| Neutros | escala `slate` |
| Sucesso / atenção / erro | `emerald` / `amber` / `red` |
| Raio / sombra | `rounded-lg` / `shadow-sm` |
| Espaçamento | múltiplos de 4px |

## Score de match (regra do produto)
- 70 ou mais: verde. 40 a 69: amarelo. Abaixo de 40: vermelho.
- Abaixo de 20: vaga oculta por padrão.
- Sempre mostrar o número, não só a cor.

## Status de candidatura
| Código | Rótulo | Progresso |
|---|---|---|
| `applied` | Candidatou | 1/4 |
| `reviewing` | Em análise | 2/4 |
| `interview` | Entrevista | 3/4 |
| `offer` | Proposta | 4/4 |
| `hired` | Contratado | 4/4 + estrela |
| `rejected` | Negativa | marca de erro na etapa |
| `withdrawn` | Retirado | neutro |

## Componentes mínimos
Botão (primário, secundário, perigo), campo com rótulo e erro, card de vaga, badge de score, indicador de status, tabela, modal, toast, estado vazio e estado de processamento.

Cada componente tem estados de hover, foco visível, desabilitado e carregando.
