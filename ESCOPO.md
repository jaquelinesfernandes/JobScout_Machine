# JobScout Machine — Escopo do Negócio

> Plataforma web para rastreamento inteligente de vagas, análise de currículo com IA e acompanhamento do processo seletivo.

---

## 1. Visão Geral

**Problema:** candidatos perdem tempo acessando múltiplas plataformas de vagas manualmente, não sabem como seu currículo se compara às exigências do mercado e não têm visibilidade estruturada sobre seu processo seletivo.

**Solução:** uma plataforma centralizada que:
- Analisa o currículo com IA e sugere melhorias
- Rastreia vagas automaticamente em múltiplas plataformas
- Calcula o percentual de compatibilidade entre o perfil e cada vaga
- Acompanha todo o processo seletivo com métricas de empregabilidade

**Usuário-alvo:** profissionais em busca ativa de emprego, especialmente na área de tecnologia, dados e negócios.

---

## 2. Fluxo Principal do Usuário

```
1. Cadastro → Login
2. Cadastrar/importar currículo
3. Receber análise de IA do currículo (score + sugestões)
4. Configurar fontes de vagas (LinkedIn, Indeed, Catho...)
5. Configurar cargos-alvo e filtros de busca
6. Visualizar vagas captadas com score de match
7. Candidatar-se às vagas
8. Registrar e acompanhar cada candidatura no tracker
9. Analisar métricas de empregabilidade no dashboard
```

---

## 3. Módulos e Funcionalidades

### 3.1 Autenticação e Conta

| Funcionalidade | Descrição | Prioridade |
|---|---|---|
| Registro de usuário | Email + senha | MVP |
| Login com JWT | Token de acesso (24h) + refresh (7d) | MVP |
| Recuperação de senha | Email com link temporário | MVP |
| Perfil do usuário | Nome, foto, configurações gerais | MVP |
| Rate limiting no login | Proteção contra brute force | MVP |

---

### 3.2 Currículo

#### 3.2.1 Cadastro Estruturado

| Campo | Tipo | Descrição |
|---|---|---|
| Dados pessoais | Texto | Nome, cidade, telefone, LinkedIn, GitHub, portfólio |
| Cargo desejado | Texto | Título profissional atual/desejado |
| Resumo profissional | Texto longo | Parágrafo de apresentação |
| Experiências profissionais | Lista | Empresa, cargo, período, descrição das atividades |
| Formação acadêmica | Lista | Instituição, curso, período, situação |
| Habilidades técnicas | Lista com nível | Tecnologia + nível (básico/intermediário/avançado/especialista) |
| Soft skills | Lista | Comunicação, liderança, etc. |
| Certificações e cursos | Lista | Nome, emissor, data, validade, link |
| Idiomas | Lista com nível | Idioma + nível (básico → fluente) |
| Projetos | Lista | Nome, descrição, tecnologias, link |

#### 3.2.2 Importação de PDF

- Upload de PDF de currículo existente
- Parsing automático com `pdfplumber` para pré-popular os campos
- Usuário revisa e ajusta os dados extraídos

#### 3.2.3 Análise de IA — Currículo

**Trigger:** usuário solicita análise ou salva alteração significativa.

**Outputs gerados pela IA (API da Groq):**

| Output | Descrição |
|---|---|
| Score de qualidade | Nota 0–100 baseada em completude, clareza e impacto |
| Avaliação por seção | Feedback específico para cada parte do currículo |
| Sugestões de redação | Reescritas para experiências e resumo com foco em impacto e palavras-chave ATS |
| Lacunas de competências | Skills técnicas ausentes para a área-alvo, rankeadas por demanda do mercado |
| Recomendações de carreira | Certificações, cursos e experiências que aumentariam a empregabilidade |
| Comparativo com o mercado | Posicionamento do perfil frente à demanda atual para cargos-alvo |
| Palavras-chave ATS | Termos relevantes ausentes que aumentariam visibilidade em sistemas de triagem |

**Regras de negócio:**
- Análise roda em segundo plano (não bloqueia a UI)
- Resultado armazenado no banco com timestamp
- Nova análise só é disparada se houver alteração no currículo
- Histórico de até 5 análises mantido por currículo

---

### 3.3 Configuração de Fontes de Vagas

| Plataforma | Método de Coleta | Status |
|---|---|---|
| Indeed | Scraping (httpx + BS4) | MVP |
| Catho | Scraping (httpx + BS4) | MVP |
| InfoJobs | Scraping (httpx + BS4) | MVP |
| Vagas.com.br | Scraping (httpx + BS4) | MVP |
| LinkedIn | exige navegador | Fora (não cabe no plano gratuito) |
| Gupy | Scraping ou API pública | Fase 4 |
| Glassdoor | exige navegador | Fora (não cabe no plano gratuito) |

**Configurações por fonte:**
- Habilitar / desabilitar
- Frequência de atualização (a cada 6h, 12h, 24h)
- Credenciais opcionais (criptografadas com Fernet)
- Última execução + status (sucesso / erro)

---

### 3.4 Configuração de Busca

| Campo | Tipo | Exemplo |
|---|---|---|
| Cargos-alvo | Lista de texto | ["Desenvolvedor Python", "Engenheiro de Dados"] |
| Localização | Lista | ["São Paulo", "Remoto"] |
| Modelo de trabalho | Multi-select | remoto / híbrido / presencial |
| Faixa salarial mínima | Inteiro | 8000 (opcional) |
| Palavras-chave incluídas | Lista | ["FastAPI", "PostgreSQL"] |
| Palavras-chave excluídas | Lista | ["Salesforce", "SAP"] |
| Nível de senioridade | Multi-select | Pleno / Sênior |

**Regras:**
- Múltiplas configurações de busca por usuário
- Uma configuração pode ser marcada como "principal"
- Alertas de email ativados por configuração (opcional)

---

### 3.5 Motor de Rastreamento de Vagas

**Processo de scraping:**
1. O agendador dispara a captação para cada fonte habilitada
2. Scraper coleta vagas conforme configuração de busca
3. Deduplicação por `content_hash` (título + empresa + localização)
4. Novas vagas são salvas e matching é enfileirado
5. Alertas de email disparados para vagas com score > 70%

**Campos capturados por vaga:**

| Campo | Descrição |
|---|---|
| Título | Cargo anunciado |
| Empresa | Nome da empresa |
| Descrição completa | Texto da vaga |
| Requisitos | Extraídos da descrição |
| Localização | Cidade / remoto |
| Modelo de trabalho | Remoto / híbrido / presencial |
| Faixa salarial | Quando disponível |
| URL original | Link para a vaga |
| Data de publicação | Quando disponível |
| Plataforma de origem | Indeed, Catho, etc. |

---

### 3.6 Matching de IA — Vagas

**Trigger:** nova vaga capturada + currículo do usuário ativo.

**Outputs gerados pela IA:**

| Output | Tipo | Descrição |
|---|---|---|
| Score de match | Inteiro 0–100 | % de compatibilidade geral |
| Skills presentes | Lista | Habilidades que o candidato tem e a vaga exige |
| Skills ausentes críticas | Lista | Requisitos obrigatórios não atendidos |
| Skills ausentes desejáveis | Lista | Diferenciais que faltam |
| Diferenciais do candidato | Lista | O que o candidato tem além do exigido |
| Sugestões para aumentar match | Lista | O que estudar/fazer para melhorar |
| Recomendação | Boolean + texto | Vale candidatar? Por quê? |

**Regras de negócio:**
- Matching em segundo plano, não em tempo real
- Prioridade de processamento: score estimado > 50% é analisado primeiro
- Cache de resultado por 48h (vaga não muda frequentemente)
- Matching reprocessado se currículo for atualizado
- Vagas com score < 20% são ocultadas por padrão (configurável)

**Exibição na listagem:**
- Score como badge colorido (verde ≥70 / amarelo ≥40 / vermelho <40)
- Skills presentes em destaque
- Skills críticas ausentes em vermelho
- Botão "Ver detalhes do match"

---

### 3.7 Tracker de Candidaturas

#### 3.7.1 Estados da Candidatura

```
APLICOU → EM ANÁLISE → ENTREVISTA → PROPOSTA → [CONTRATADO / NEGATIVA / RETIRADO]
```

| Status | Código | Checkboxes | Descrição |
|---|---|---|---|
| Candidatou | `applied` | ■□□□ | Currículo enviado |
| Em análise | `reviewing` | ■■□□ | Recrutador visualizou |
| Entrevista | `interview` | ■■■□ | Entrevista agendada/realizada |
| Proposta | `offer` | ■■■■ | Oferta formal recebida |
| Contratado | `hired` | ■■■■ + ★ | Contratação confirmada |
| Negativa | `rejected` | ■✗□□ | Recusado em alguma etapa |
| Retirado | `withdrawn` | — | Candidato desistiu |

#### 3.7.2 Campos por Candidatura

| Campo | Obrigatório | Descrição |
|---|---|---|
| Vaga | Sim | Vaga do banco (captada ou manual) |
| Status | Sim | Estado atual |
| Data de aplicação | Sim | Quando enviou o currículo |
| Data da entrevista | Não | Quando agendada |
| Tipo de entrevista | Não | RH / técnica / case / banca |
| Valor da proposta | Não | Salário ofertado |
| Etapa da negativa | Não | Em qual etapa foi recusado |
| Motivo da negativa | Não | Texto livre — o que o recrutador informou |
| Motivo percebido | Não | Avaliação do próprio candidato |
| Notas pessoais | Não | Impressões, pontos de atenção |
| Histórico de status | Automático | Log de mudanças com timestamp |

#### 3.7.3 Regras

- Candidatura pode ser criada a partir de vaga captada pelo sistema ou manualmente
- Histórico de mudanças de status é imutável (append-only)
- Lembretes de entrevista por email (1 dia antes)
- Vaga candidatada é "arquivada" para o usuário (não some da listagem)

---

### 3.8 Dashboard de Analytics

#### 3.8.1 Métricas de Empregabilidade

| Métrica | Cálculo |
|---|---|
| Score de empregabilidade | Média ponderada: qualidade do currículo (40%) + match médio das vagas (40%) + taxa de resposta (20%) |
| Taxa de resposta | Candidaturas que avançaram para "em análise" / total candidaturas |
| Taxa de entrevista | Candidaturas que chegaram a "entrevista" / total candidaturas |
| Taxa de proposta | Candidaturas com "proposta" / total candidaturas |

#### 3.8.2 Funil de Candidaturas

```
Visualizadas → Candidatou → Em análise → Entrevista → Proposta → Contratado
```

Exibido como gráfico de funil com % em cada etapa.

#### 3.8.3 Análise de Rejeições

| Análise | Descrição |
|---|---|
| Rejeições por etapa | Em qual etapa ocorrem mais negativas |
| Motivos mais frequentes | Nuvem de palavras / ranking dos motivos informados |
| Correlação match × resultado | Vagas com score alto têm mais sucesso? |
| Rejeições por plataforma | Qual fonte tem melhor taxa de aprovação |

#### 3.8.4 Evolução Temporal

- Gráfico de candidaturas por semana/mês
- Evolução do score de empregabilidade ao longo do tempo
- Evolução do match médio (currículo melhorou?) 

#### 3.8.5 Top Insights (IA)

Resumo textual gerado pela IA com:
- O que está funcionando (plataformas/cargos com melhor resposta)
- O que precisa melhorar (skills mais rejeitadas)
- Próxima ação recomendada

---

## 4. Regras de Negócio Transversais

### 4.1 Isolamento de Dados
- Cada usuário vê somente seus próprios dados
- Nenhum dado de um usuário é acessível por outro
- Chave `user_id` obrigatória em todas as queries principais

### 4.2 IA Assíncrona
- Nenhuma chamada de IA bloqueia uma requisição HTTP
- Toda análise roda em segundo plano, com o estado gravado no banco
- UI mostra estado "em análise..." com polling HTMX até resultado disponível

### 4.3 Privacidade
- Currículo e candidaturas são dados sensíveis — não compartilhados
- A IA é a Groq (serviço externo): retirar nome e contatos antes do envio e avisar a pessoa
- Credenciais de plataformas criptografadas em repouso (Fernet)
- Senhas com bcrypt (cost factor 12)

### 4.4 Resiliência do Scraping
- Falha de um scraper não afeta outros
- Erros de scraping registrados com log estruturado
- Retry automático com backoff exponencial (3 tentativas)
- Rate limiting respeitado por plataforma (delay entre requests)

### 4.5 Retenção de Dados
- Histórico de vagas, matches e candidaturas é apagado após 6 meses (detalhes em `docs/jobscout.prd`)
- Conta, currículo e configurações são mantidos

---

## 5. Requisitos Não Funcionais

| Requisito | Meta |
|---|---|
| Tempo de resposta (pages) | < 500ms (p95) |
| Tempo de análise de IA | < 60s por currículo (API da Groq) |
| Tempo de matching | < 30s por vaga |
| Disponibilidade | 99% (uso pessoal — single node) |
| Responsividade | Funcional em mobile (≥ 375px) |
| Dados persistentes | Backup diário do PostgreSQL |

---

## 6. Fora do Escopo (MVP)

- Plataforma SaaS aberta ao público (o uso é da autora e de pessoas próximas, por convite, com dados isolados por usuário)
- Integração com APIs pagas de plataformas
- Envio automático de currículo
- Gerador de carta de apresentação
- Sistema de indicações / networking
- App mobile nativo
- Integração com calendário para entrevistas
- Suporte a múltiplos idiomas na interface

---

## 7. Stack Técnica Resumida

| Camada | Tecnologia | Justificativa |
|---|---|---|
| Backend | FastAPI + Python 3.12 | Async, tipagem forte, OpenAPI automático |
| Frontend | HTMX + Jinja2 + TailwindCSS | Server-side rendering, sem SPA separado |
| Banco de dados | PostgreSQL (Neon) + SQLModel | Robusto, JSONB para dados semiestruturados |
| IA / LLM | API da Groq (modelo a definir) | Plano gratuito, com limites de uso; dados saem para o provedor |
| Tarefas | segundo plano no app + agendador (GitHub Actions) | um único processo |
| Scraping | httpx + BeautifulSoup | apenas fontes que funcionam sem navegador |
| Containerização | Docker (Compose só no desenvolvimento) | ambiente reproduzível |
| Produção | Render (plano gratuito) | HTTPS incluído, custo zero |

---

## 8. Referências de API Internas

### Endpoints principais

```
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me

GET    /api/resumes/
POST   /api/resumes/
GET    /api/resumes/{id}
PUT    /api/resumes/{id}
POST   /api/resumes/{id}/analyze     → dispara análise de IA
GET    /api/resumes/{id}/analysis    → resultado da análise

GET  /api/job-sources/               → fontes configuradas
PUT  /api/job-sources/{platform}     → habilitar/desabilitar

GET  /api/search-configs/
POST /api/search-configs/
PUT  /api/search-configs/{id}

GET  /api/jobs/                      → vagas captadas + score
GET  /api/jobs/{id}
GET  /api/jobs/{id}/match            → detalhes do matching

GET    /api/applications/
POST   /api/applications/
GET    /api/applications/{id}
PATCH  /api/applications/{id}/status → avançar etapa
DELETE /api/applications/{id}

GET  /api/analytics/summary
GET  /api/analytics/funnel
GET  /api/analytics/rejections
GET  /api/analytics/timeline
```

---

*Documento gerado em Novembro/2026 — versão inicial do escopo.*
*Atualizar conforme decisões de produto evoluírem.*
