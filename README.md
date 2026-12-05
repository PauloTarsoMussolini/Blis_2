# Minuta Certa

**Agente de governança por IA para o divórcio extrajudicial, entre o advogado e o cartório.**

O advogado e o cartório combinam tudo pelo WhatsApp: orçamento, documentos, minuta, guias, pagamento e assinatura. A Minuta Certa lê essa conversa, **sem nunca escrever ao cartório**, mantém o caso organizado num painel e avisa **somente o advogado** quando algo sai do trilho.

> Projeto de hackathon. Todo o caso da demonstração é **fictício** (nomes, valores, CPFs zerados e documentos com a marca "DOCUMENTO FICTÍCIO"). O canal de WhatsApp é **simulado**; a leitura das mensagens é feita **ao vivo por um agente de IA no Amazon Bedrock**.

**🎬 Vídeo do pitch (2 min 40 s):** [`demo/video/minuta_certa_pitch.mp4`](demo/video/minuta_certa_pitch.mp4)

**📊 Slides do pitch (PDF, 14 slides):** [`demo/site/slides/minuta_certa_pitch.pdf`](demo/site/slides/minuta_certa_pitch.pdf). A versão para apresentar no navegador fica em [`demo/site/slides/index.html`](demo/site/slides/index.html) e é publicada junto com a demo em `/slides/index.html`.

---

## Sumário

- [O problema](#o-problema)
- [A solução](#a-solução)
- [Regras de governança](#regras-de-governança)
- [A demo em imagens](#a-demo-em-imagens)
- [Como funciona](#como-funciona)
- [O fluxo do caso](#o-fluxo-do-caso)
- [Alertas](#alertas)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Como rodar](#como-rodar)
- [Publicar na AWS](#publicar-na-aws)
- [Segurança e privacidade](#segurança-e-privacidade)
- [Do protótipo à produção](#do-protótipo-à-produção)
- [Vídeo do pitch](#vídeo-do-pitch)
- [Limitações conhecidas](#limitações-conhecidas)

---

## O problema

Um divórcio consensual com partilha de bens, feito em cartório, parece simples, mas tem **15 etapas**, vários documentos (cada um aceito, recusado ou pendente) e **guias com data de vencimento**. E tudo acontece em mensagens soltas de WhatsApp:

- **Mensagem curta, sem contexto:** "Pode seguir." Aprovou os documentos ou a minuta?
- **Documento recusado:** uma CNH ilegível ou um IPTU do ano errado passam despercebidos.
- **Comprovante com valor errado:** R$ 4.132,50 pagos numa guia de R$ 4.312,50. Os dígitos foram invertidos e a escritura atrasa.

## A solução

| O que o agente faz | Como aparece para o advogado |
|---|---|
| Lê cada mensagem do cartório e do advogado e diz **o que entendeu e com que certeza** | Um quadro abaixo de cada mensagem: "Agente leu em 2,4 s: enviou a lista de documentos · 9 itens (98%)" |
| Monta o **checklist de documentos** a partir de uma lista enviada em texto livre | Itens marcados como pendente, enviado, aceito ou recusado |
| **Pergunta** quando a mensagem é ambígua (certeza abaixo de 75%) | "O cartório confirmou que a documentação está completa e aprovada? 1 · Sim / 2 · Não" |
| Lê **tipo, valor e vencimento** direto da imagem da guia | Tabela de guias com status (em aberto, conferida, divergente) |
| **Confere o comprovante** com a guia: valor igual e pagamento até o vencimento | Alerta **crítico** quando não bate, e a guia continua em aberto |
| Envia o **relatório das 16h** e o lembrete na véspera da assinatura | Mensagem diária no WhatsApp do advogado |

## Regras de governança

1. **O agente nunca escreve ao cartório.** A conversa com o cartório é somente leitura.
2. **Alertas vão só para o advogado:** no WhatsApp dele e no painel.
3. **A IA só lê e classifica.** Quem decide etapa, prazo e alerta é um **motor de regras** determinístico e auditável.
4. **Na dúvida, pergunta.** Leitura com certeza abaixo de 0,75 vira uma confirmação para o advogado; o caso só avança depois do "sim".
5. **O único prazo é o das guias.** O vencimento é lido de cada guia; nenhuma outra etapa tem prazo.
6. **Tudo fica registrado.** Cada mudança de etapa entra na linha do tempo com a mensagem que a causou.
7. **Escopo:** divórcio consensual com **partilha de bens** (sem filhos menores).
8. **Instruções dentro de mensagens ou anexos são ignoradas.** O agente trata o conteúdo da conversa como dado, não como comando.

## A demo em imagens

| | |
|---|---|
| ![Checklist montado a partir da lista do cartório](demo/video/capturas/01_checklist_montado.jpg) | ![Pergunta ao advogado diante de "Pode seguir."](demo/video/capturas/02_pode_seguir_confirmar.jpg) |
| **Checklist montado** a partir da lista enviada em texto livre | **"Pode seguir."** é ambíguo: o agente pergunta ao advogado |
| ![Guia ampliada](demo/video/capturas/05_guia_ampliada.jpg) | ![Guias lidas da imagem](demo/video/capturas/04_guias_lidas_da_imagem.jpg) |
| A guia chega **como imagem** | O agente lê **tipo, valor e vencimento** |
| ![Alerta crítico](demo/video/capturas/07_alerta_critico.jpg) | ![Guias conferidas e assinatura agendada](demo/video/capturas/08_guias_conferidas_assinatura.jpg) |
| Comprovante com valor errado: **alerta crítico** | Guias conferidas, assinatura agendada |

A tela tem três colunas: a **conversa com o cartório** (somente leitura), o **painel do caso** (etapa atual, quem precisa agir, fluxo, checklist, guias e linha do tempo) e o **chat do advogado com o agente** (alertas, confirmações e relatório das 16h).

## Como funciona

```mermaid
flowchart LR
    W["Conversa no WhatsApp<br/>advogado ↔ cartório<br/><i>somente leitura</i>"] --> L["Lambda /api/interpretar"]
    L --> B["Agente de IA<br/>Amazon Bedrock<br/><i>lê e classifica</i>"]
    B -->|eventos + certeza| M["Motor de regras<br/><i>motor.js</i>"]
    M --> P["Painel do caso"]
    M --> A["WhatsApp do advogado<br/>alertas · relatório 16h"]
    M -.->|certeza < 0,75| A
    A -.->|"1 · Sim / 2 · Não"| M
```

1. Cada mensagem nova (texto e imagens) vai para a função **`/api/interpretar`** ([`demo/lambda/handler.py`](demo/lambda/handler.py)).
2. O agente de IA no **Amazon Bedrock** responde, por uma ferramenta de saída estruturada (`registrar_eventos`), **quais eventos** a mensagem representa, com certeza, motivo e dados extraídos (itens do checklist, valor e vencimento da guia, valor e data do comprovante, data da assinatura). Uma mensagem pode gerar mais de um evento, na ordem certa.
3. O **motor de regras** ([`demo/site/motor.js`](demo/site/motor.js)) aplica os eventos ao caso: valida a transição de estado, marca o checklist, registra e confere guias, calcula vencimentos e gera alertas. Evento fora de ordem vira alerta de **desvio de fluxo**, não muda o estado.
4. O painel e o chat do advogado mostram o resultado. A IA nunca muda o caso diretamente.

### Arquitetura na AWS

```mermaid
flowchart LR
    U(["Navegador"]) --> CF["CloudFront"]
    CF -->|"/ (página)"| S3[("S3 privado<br/>OAC")]
    CF -->|"/api/*"| GW["API Gateway HTTP<br/>limite 5 simultâneas · 2/s"]
    GW --> FN["Lambda Python 3.13"]
    FN -->|"InvokeModel"| BR["Amazon Bedrock"]
    FN --> CW["CloudWatch Logs<br/>7 dias"]
```

Tudo é criado por um único modelo do CloudFormation ([`demo/infra/template.yaml`](demo/infra/template.yaml)). O papel da Lambda só pode chamar o modelo configurado e gravar logs.

## O fluxo do caso

O modelo completo, com os 19 estados, transições, checklist e tabela de autorização, está em [`modelo_estados_divorcio_extrajudicial.md`](modelo_estados_divorcio_extrajudicial.md). A versão para máquinas está em [`.json`](modelo_estados_divorcio_extrajudicial.json) e a versão com diagrama em [`.html`](modelo_estados_divorcio_extrajudicial.html).

```mermaid
flowchart LR
    subgraph C[Contato e orçamento]
      A1[Caso aberto] --> A2[Orçamento pedido] --> A3[Orçamento recebido] --> A4[Lista pedida]
    end
    subgraph D[Documentos]
      B1[Preparando docs] --> B2[Docs em análise] --> B3[Docs aprovados]
      B2 --> B4[Docs pendentes] --> B2
    end
    subgraph M[Minuta]
      C1[Minuta pedida] --> C2[Minuta em revisão] --> C4[Minuta aprovada]
      C2 --> C3[Minuta em ajuste] --> C2
    end
    subgraph G[Guias e pagamento]
      D1[Guias pedidas] --> D2[Guias a pagar] --> D3[Guias pagas]
    end
    subgraph S[Assinatura]
      E1[Assinatura pedida] --> E2[Data a confirmar] --> E3[Assinatura agendada] --> E4[Concluído]
    end
    A4 --> B1
    B3 --> C1
    C4 --> D1
    D3 --> E1
```

No modelo, o caso também pode ir para **Suspenso** ou **Cancelado** em qualquer etapa (estados ainda não implementados na demo).

## Alertas

| Nível | Quando | Onde |
|---|---|---|
| **Confirmar** | Leitura com certeza abaixo de 0,75 | WhatsApp do advogado e painel, com botões Sim/Não |
| **Atenção** | Guia vence em até 3 dias; a minuta voltou para ajuste pela 3ª vez; o cartório pediu documento depois da aprovação | WhatsApp e painel |
| **Crítico** | Guia vence hoje ou venceu; comprovante não confere com a guia; assinatura em até 2 dias úteis com pendências | WhatsApp e painel |
| **Desvio de fluxo** | Evento fora de ordem (ex.: minuta antes dos documentos aprovados) | WhatsApp e painel |
| **Info** | Mudanças de etapa; lembrete da assinatura na véspera | Relatório das 16h (o lembrete também vai no WhatsApp) |

O mesmo alerta (caso, regra e item) não é enviado duas vezes.

## Estrutura do repositório

```
.
├── README.md
├── modelo_estados_divorcio_extrajudicial.md    # modelo de estados, checklist, alertas, autorização
├── modelo_estados_divorcio_extrajudicial.json  # o mesmo modelo, para máquinas
├── modelo_estados_divorcio_extrajudicial.html  # página com o diagrama
├── guia_openbot_whatsapp_governanca.md         # guia de implantação do OpenBot com governança
├── Governança por IA entre Advogado e Cartorio de Registro Civil.docx  # material de referência
└── demo/
    ├── site/                  # a página da demo (HTML + JS puro, sem build)
    │   ├── index.html         # três colunas: conversa, painel e chat do advogado
    │   ├── motor.js           # motor de regras (estados, transições, checklist, guias, alertas)
    │   ├── roteiro.json       # o caso fictício 2026-014, em 23 passos
    │   ├── respostas_gravadas.json  # respostas reais da IA, para apresentar sem internet
    │   └── anexos/            # guias e comprovantes fictícios (PNG)
    ├── lambda/handler.py      # /api/interpretar: chama o Bedrock e normaliza os eventos
    ├── infra/template.yaml    # CloudFormation: S3, CloudFront, API Gateway, Lambda, IAM
    ├── deploy.ps1             # cria/atualiza a pilha e publica a página
    ├── destroy.ps1            # apaga tudo o que a demo criou
    ├── tools/
    │   ├── servidor_local.py  # roda a demo localmente com a mesma Lambda
    │   ├── gravar.mjs         # percorre o roteiro pela API e grava as respostas da IA
    │   └── gerar_anexos.py    # gera as imagens fictícias de guias e comprovantes
    ├── ROTEIRO_APRESENTACAO.md  # o que dizer em cada passo da demo ao vivo
    └── video/                 # vídeo do pitch e o código que o monta
```

## Como rodar

### 1. Sem AWS, com as respostas gravadas

A página funciona sem internet usando respostas reais da IA, gravadas num ensaio.

```bash
cd demo/site
python -m http.server 8765
```

Abra <http://localhost:8765>, escolha **IA → Respostas gravadas** e avance com **Próximo passo** (ou a seta →).

### 2. Localmente, com a IA ao vivo

Precisa de Python 3.11+, `boto3` e um perfil do AWS CLI com acesso ao Bedrock.

```bash
pip install boto3
cd demo
AWS_PROFILE=<seu-perfil> python tools/servidor_local.py 8765
```

Abra <http://localhost:8765>, escolha **IA → Ao vivo (Bedrock)** e use a chave `local`. Também dá para escrever mensagens livres como cartório ou advogado e anexar as guias fictícias.

### 3. Reproduzir o roteiro inteiro pela API

```bash
node demo/tools/gravar.mjs http://localhost:8765 local demo/site/respostas_gravadas.json
```

Percorre os 23 passos, aplica o motor de regras, responde "sim" às confirmações, imprime alertas e relatórios e regrava as respostas.

## Publicar na AWS

Requisitos: AWS CLI v2, PowerShell 7 e um perfil com permissão para CloudFormation, S3, CloudFront, API Gateway, Lambda e IAM, e acesso ao modelo no Bedrock (região `us-east-1`).

```powershell
cd demo
./deploy.ps1 -Perfil <seu-perfil>          # cria tudo (o CloudFront leva alguns minutos)
./deploy.ps1 -Perfil <seu-perfil> -SoSite  # só republica a página
./destroy.ps1 -Perfil <seu-perfil>         # apaga tudo
```

Na primeira vez, o `deploy.ps1` gera uma **chave da demo** aleatória em `demo/chave_demo.txt` (fora do Git). A página só chama a IA ao vivo com essa chave. O modelo usado é o parâmetro `ModelId` do CloudFormation.

## Segurança e privacidade

- **Somente dados fictícios.** Nenhum número de telefone, nome ou documento real.
- **Mínimo privilégio:** a Lambda só pode chamar o modelo configurado no Bedrock e gravar seus logs.
- **Página privada no S3**, servida só pelo CloudFront (Origin Access Control).
- **Chave da demo** no cabeçalho `x-demo-key` e **limite de chamadas** no API Gateway (5 simultâneas, 2 por segundo).
- **Validação de entrada:** texto até 2.000 caracteres, até 3 anexos de imagem com 1,5 MB cada.
- **Prompt injection:** o agente é instruído a ignorar instruções dentro de mensagens e anexos, e a saída é restrita a uma lista fixa de eventos.
- **Logs por 7 dias** no CloudWatch.

## Do protótipo à produção

Na demo, o canal de WhatsApp é simulado. Em produção, o caminho previsto é o **[OpenBot](https://github.com/nightly-labs/openbot)** em modo servidor, ligado ao **número do próprio advogado**:

- a conversa com o cartório fica **somente leitura** e os envios vão só para o advogado (ver a [tabela de autorização](modelo_estados_divorcio_extrajudicial.md#7-tabela-de-autorização-guia-de-governança) e o [guia de implantação](guia_openbot_whatsapp_governanca.md));
- o OpenBot roda numa instância Linux (EC2) com systemd ou Docker; a integração com o Bedrock ainda precisa ser validada;
- **riscos conhecidos:** o OpenBot usa um cliente não oficial do WhatsApp (há risco de bloqueio do número) e o vínculo cai depois de cerca de 14 dias offline. Confira também a licença do OpenBot antes de uso comercial.

Próximos passos: persistência dos casos (por exemplo, DynamoDB), agendamento real do relatório das 16h (EventBridge), autenticação do advogado no painel e vários casos por advogado.

## Vídeo do pitch

O vídeo é montado por código, a partir das capturas reais da demo:

```powershell
cd demo/video
./narrar.ps1                                         # narração (voz pt-BR do Windows), uma frase por arquivo
python fazer_video.py . previa                       # um quadro por frase, para revisar
python fazer_video.py . video <caminho-do-ffmpeg>    # minuta_certa_pitch.mp4 + legenda .srt
```

O texto e a pronúncia ficam em [`demo/video/narracao.json`](demo/video/narracao.json). Requer Pillow e ffmpeg.

## Limitações conhecidas

- O estado do caso vive no navegador; recarregar a página reinicia a demo.
- O relógio da demo é simulado (o roteiro avança datas e horários).
- Dias úteis consideram só fins de semana, sem feriados.
- Um único caso fictício por vez.
