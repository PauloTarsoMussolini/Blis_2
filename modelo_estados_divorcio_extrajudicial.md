# Modelo de estados e checklist: divórcio extrajudicial (advogado ↔ cartório)

**Base:** `Governança por IA entre Advogado e Cartorio de Registro Civil.docx` (passos 1–15) e `guia_openbot_whatsapp_governanca.md`.
**Versão:** 0.3, 5 de dezembro de 2026.
**Escopo:** somente a partilha de bens. Questões sobre filhos (guarda, visitas, alimentos) ficam fora do modelo.
**Arquivo de máquina:** `modelo_estados_divorcio_extrajudicial.json`, com os mesmos estados, eventos, prazos e alertas para o painel e o agente.

## 0. Regras do agente

| Regra | Decisão |
| --- | --- |
| Conversa advogado ↔ cartório | **Somente leitura.** O agente nunca escreve, responde, reage ou envia arquivo ao cartório. No OpenBot, o contato ou grupo do cartório fica em **Read only**. |
| Destinatário dos alertas | **Somente o advogado**, por dois canais: WhatsApp do advogado e painel. |
| Relatório diário | Todo dia útil às **16h**, no WhatsApp do advogado e no painel. |
| Cobranças ao cartório | O agente **sugere** ao advogado o que cobrar e de quem. Quem envia é sempre o advogado. |
| Prazos | **Só o pagamento das guias tem prazo:** o vencimento lido de cada guia. As demais etapas não têm prazo (seção 3). |
| Dúvida de leitura | Se o agente não tiver certeza sobre o que uma mensagem significa, **não muda o estado**. Ele pede confirmação ao advogado no painel e no WhatsApp. |
| Rastreabilidade | Toda transição registra a mensagem de origem (data, hora, autor) e se foi automática ou confirmada pelo advogado. |
| Conteúdo dos alertas no WhatsApp | Somente o necessário: caso, etapa, pendência, prazo e valor. Sem anexos e sem números de documentos pessoais. Os detalhes ficam no painel. |

## 1. Diagrama de estados

```mermaid
stateDiagram-v2
    [*] --> CASO_ABERTO
    CASO_ABERTO --> ORCAMENTO_SOLICITADO: A pede orçamento + briefing (P1-P2)
    ORCAMENTO_SOLICITADO --> ORCAMENTO_RECEBIDO: C informa valor
    ORCAMENTO_RECEBIDO --> LISTA_DOCS_SOLICITADA: A pede lista de documentos (P3)
    ORCAMENTO_SOLICITADO --> LISTA_DOCS_SOLICITADA: A pede orçamento e lista juntos
    LISTA_DOCS_SOLICITADA --> DOCS_EM_PREPARACAO: C envia lista (P4)
    DOCS_EM_PREPARACAO --> DOCS_EM_ANALISE: A envia documentos + minuta da partilha (P4)
    DOCS_EM_ANALISE --> DOCS_PENDENTES: C aponta faltantes (P5)
    DOCS_PENDENTES --> DOCS_EM_ANALISE: A complementa (P6)
    DOCS_EM_ANALISE --> DOCS_APROVADOS: C confirma documentação
    DOCS_APROVADOS --> MINUTA_SOLICITADA: A pede minuta da escritura (P7)
    DOCS_EM_ANALISE --> MINUTA_SOLICITADA: A pede minuta sem aprovação explícita (alerta)
    MINUTA_SOLICITADA --> MINUTA_EM_REVISAO: C envia minuta
    MINUTA_EM_REVISAO --> MINUTA_EM_AJUSTE: A devolve com alterações/dúvidas (P8)
    MINUTA_EM_AJUSTE --> MINUTA_EM_REVISAO: C responde / nova minuta (P9-P10)
    MINUTA_EM_REVISAO --> MINUTA_APROVADA: A dá OK (P8)
    MINUTA_EM_REVISAO --> GUIAS_SOLICITADAS: A dá OK + pede guias (P10)
    MINUTA_APROVADA --> GUIAS_SOLICITADAS: A pede guias (P10)
    GUIAS_SOLICITADAS --> GUIAS_A_PAGAR: C envia guias (P11)
    GUIAS_A_PAGAR --> GUIAS_PAGAS: comprovantes de todas as guias conferidos (P12)
    GUIAS_PAGAS --> ASSINATURA_SOLICITADA: A pede agendamento (P13)
    ASSINATURA_SOLICITADA --> DATA_A_CONFIRMAR: C propõe data/hora (P14)
    DATA_A_CONFIRMAR --> ASSINATURA_SOLICITADA: A recusa e pede outra data
    DATA_A_CONFIRMAR --> ASSINATURA_AGENDADA: A confirma (P15)
    ASSINATURA_AGENDADA --> CONCLUIDO: A marca escritura assinada no painel
    CONCLUIDO --> [*]
```

`A` = advogado, `C` = cartório, `P#` = passo do documento original.
Em qualquer estado, o advogado pode mover o caso no painel para **SUSPENSO** (o caso volta depois ao estado anterior) ou **CANCELADO** (estado final).

## 2. Estados

"Quem age" diz de quem o fluxo depende. Quando é o cartório, o relatório das 16h mostra há quantos dias úteis o caso espera por ele, e o advogado decide se cobra. **O agente não envia cobrança.**

| # | Estado | Passo | Quem age | O que falta para avançar | Sai por |
| --- | --- | --- | --- | --- | --- |
| 1 | `CASO_ABERTO` | 1 | Advogado | Cadastrar o caso no painel (partes, cartório, filhos, bens) e pedir orçamento ao cartório | `EV_A_PEDE_ORCAMENTO` |
| 2 | `ORCAMENTO_SOLICITADO` | 2 | Cartório | Cartório informar o valor da escritura | `EV_C_ENVIA_ORCAMENTO`, `EV_A_PEDE_LISTA_DOCS` |
| 3 | `ORCAMENTO_RECEBIDO` | 2–3 | Advogado | Advogado aceitar o orçamento e pedir a lista de documentos | `EV_A_PEDE_LISTA_DOCS` |
| 4 | `LISTA_DOCS_SOLICITADA` | 3 | Cartório | Cartório enviar a lista de documentos | `EV_C_ENVIA_LISTA_DOCS` |
| 5 | `DOCS_EM_PREPARACAO` | 4 | Advogado | Enviar todos os itens obrigatórios do checklist (seção 5) e a minuta da partilha | `EV_A_ENVIA_DOCS` (com checklist completo) |
| 6 | `DOCS_EM_ANALISE` | 5 | Cartório | Cartório conferir e responder | `EV_C_APONTA_PENDENCIA`, `EV_C_APROVA_DOCS`, `EV_A_PEDE_MINUTA` |
| 7 | `DOCS_PENDENTES` | 5–6 | Advogado | Analisar e enviar cada item apontado pelo cartório | `EV_A_ENVIA_DOCS` (todas as pendências cobertas) |
| 8 | `DOCS_APROVADOS` | 6–7 | Advogado | Pedir a minuta da escritura | `EV_A_PEDE_MINUTA` |
| 9 | `MINUTA_SOLICITADA` | 7 | Cartório | Cartório enviar a minuta | `EV_C_ENVIA_MINUTA` |
| 10 | `MINUTA_EM_REVISAO` | 8 / 10 | Advogado | Conferir a minuta e responder com OK ou alterações | `EV_A_APROVA_MINUTA`, `EV_A_DEVOLVE_MINUTA` |
| 11 | `MINUTA_EM_AJUSTE` | 9 | Cartório | Cartório responder às dúvidas ou enviar nova minuta | `EV_C_ENVIA_MINUTA`, `EV_C_RESPONDE_DUVIDAS` |
| 12 | `MINUTA_APROVADA` | 9–10 | Advogado | Pedir as guias de pagamento | `EV_A_PEDE_GUIAS` |
| 13 | `GUIAS_SOLICITADAS` | 10 | Cartório | Cartório enviar as guias (emolumentos e impostos) | `EV_C_ENVIA_GUIA` |
| 14 | `GUIAS_A_PAGAR` | 11–12 | Advogado | Conferir valores, pagar e enviar o comprovante de **cada** guia até o vencimento lido da guia | todas as guias com status `CONFERIDA` |
| 15 | `GUIAS_PAGAS` | 12–13 | Advogado | Pedir o agendamento da assinatura | `EV_A_PEDE_AGENDAMENTO` |
| 16 | `ASSINATURA_SOLICITADA` | 13 | Cartório | Cartório propor data, hora e modalidade (presencial ou virtual) | `EV_C_PROPOE_DATA` |
| 17 | `DATA_A_CONFIRMAR` | 14–15 | Advogado | Validar a data com as partes e confirmar ao cartório | `EV_A_CONFIRMA_DATA`, `EV_A_RECUSA_DATA` |
| 18 | `ASSINATURA_AGENDADA` | 15 | — | Aguardar a data; o agente lembra o advogado | `EV_PAINEL_CONCLUIR` |
| 19 | `CONCLUIDO` | — | — | Estado final | — |
| — | `SUSPENSO` | — | Advogado | Pausa manual; o caso sai do relatório, mas guia em aberto continua gerando alerta | `EV_PAINEL_RETOMAR` (volta ao estado anterior) |
| — | `CANCELADO` | — | — | Estado final | — |

### Regras de transição

1. **Uma mensagem pode disparar mais de um evento.** Exemplo: "segue OK na minuta, favor enviar as guias" dispara `EV_A_APROVA_MINUTA` e depois `EV_A_PEDE_GUIAS`. Os eventos são aplicados em ordem.
2. **Fora de ordem não é bloqueado, é sinalizado.** O agente só observa e não pode impedir que algo aconteça. Quando a conversa pula uma etapa, ele registra a transição e alerta o advogado (seção 4, `DESVIO_FLUXO`). Exemplos: pedir a minuta sem a documentação aprovada; pedir agendamento com guia em aberto.
3. **Novo pedido de documento depois da aprovação.** Se o cartório pedir documento em `DOCS_APROVADOS` ou em qualquer estado depois dele, o item entra no checklist como pendência. O estado principal não volta, mas o caso fica com a marca `PENDENCIA_DOC_TARDIA`, que impede a passagem para `ASSINATURA_AGENDADA` sem alerta.
4. **Contagem de voltas da minuta.** Cada volta `MINUTA_EM_REVISAO → MINUTA_EM_AJUSTE` incrementa `rodadas_minuta`. A partir da 3ª volta, o advogado recebe um alerta `ATENCAO`.
5. **Ao entrar em um estado**, o agente registra a data de entrada e o evento na linha do tempo.

## 3. Prazos: só o pagamento das guias

Só o pagamento das guias tem prazo. As outras etapas não têm prazo e não geram alerta de atraso. O painel e o relatório das 16h mostram há quantos dias úteis o caso está parado, apenas como informação.

| O quê | Prazo | Origem |
| --- | --- | --- |
| Cada guia (emolumentos, ITCMD, ITBI, outra) | **Vencimento impresso na guia** | O agente lê da guia. Se não conseguir ler com segurança, pede confirmação ao advogado |
| Pagamento da certidão de casamento (sub-fluxo 5.1) | Sem prazo; fica como pendência até o comprovante | Não é guia |

Datas que não são prazo, mas geram aviso:

| Data | Regra | Aviso |
| --- | --- | --- |
| Assinatura | Data e hora marcadas pelo cartório | Lembrete 1 dia útil antes; alerta crítico se houver pendência a 2 dias úteis ou menos |
| Validade de documentos | Certidão de casamento e comprovante de residência emitidos até **90 dias** antes da assinatura (confirmado pelo dev). Se o cartório informar outra validade, vale a dele | Atenção se o documento perder a validade antes da assinatura |

## 4. Alertas

### Níveis

| Nível | Quando | WhatsApp | Painel |
| --- | --- | --- | --- |
| `INFO` | Mudança de estado; guia, minuta ou data recebida | Só no relatório das 16h | Linha do tempo |
| `ATENCAO` | Guia vence em **3 dias corridos** ou menos; 3ª volta da minuta; documento perde a validade antes da assinatura | Imediato | Destaque amarelo |
| `CRITICO` | Guia vence **hoje** ou venceu sem comprovante; comprovante diverge da guia; assinatura em **2 dias úteis** ou menos com pendência aberta | Imediato | Topo do painel |
| `DESVIO_FLUXO` | A conversa pulou uma etapa (regra 2 da seção 2) | Imediato | Marca no caso |
| `CONFIRMAR` | O agente não tem certeza do que uma mensagem significa | Imediato, com a pergunta | Botões Confirmar / Corrigir |

**Relatório das 16h:** todo dia útil às 16h, no WhatsApp do advogado e no painel. Para cada caso ativo: estado, quem age, há quantos dias úteis está parado, documentos pendentes e guias em aberto com vencimento.
**Deduplicação:** o mesmo alerta (caso + regra + item) é enviado no máximo uma vez por dia útil, exceto `CRITICO`.

### Modelos de mensagem (WhatsApp do advogado)

```
Relatório 16h · 05/12

Caso 2026-014 (Silva/Souza) · 2º RCPN
Etapa: guias a pagar. Quem age: você.
ITCMD R$ 4.312,50 vence 10/12, sem comprovante.
Emolumentos R$ 2.180,00: conferida.

Caso 2026-021 (Lima/Rocha) · 1º RCPN
Etapa: minuta pedida. Quem age: cartório, parado há 4 dias úteis.
```

```
[CRITICO] Caso 2026-014 — Guia ITCMD
R$ 4.312,50 vence HOJE (05/12). Comprovante ainda não enviado.
```

```
[CONFIRMAR] Caso 2026-014
O cartório escreveu: "pode seguir". Isso aprova a documentação?
Responda 1 = sim, 2 = não, ou confirme no painel.
```

## 5. Checklist de documentos

O agente marca cada item a partir dos anexos e mensagens do advogado na conversa. Um item fica **Enviado** quando o arquivo é identificado e **Aceito** quando o cartório não o aponta como pendência na análise (ou o aprova de forma explícita). Os itens condicionais só entram no caso conforme o cadastro do painel.

**Status de cada item:** `NAO_APLICAVEL` · `PENDENTE` · `ENVIADO` · `RECUSADO` (o cartório pediu de novo ou complemento) · `ACEITO` · `VENCIDO` (validade expirou antes da assinatura).

### 5.1 Documentos das partes

| ID | Documento | Quando é exigido | Validação automática |
| --- | --- | --- | --- |
| D01 | Certidão de casamento atualizada | Sempre | Data de emissão ≤ 90 dias na data da assinatura (seção 3) |
| D02 | RG ou CNH — cônjuge 1 | Sempre | Nome confere com a certidão; documento legível |
| D03 | RG ou CNH — cônjuge 2 | Sempre | Nome confere com a certidão; documento legível |
| D04 | Comprovante de residência — cônjuge 1 | Sempre | Emissão ≤ 90 dias |
| D05 | Comprovante de residência — cônjuge 2 | Sempre | Emissão ≤ 90 dias |
| D06 | Certidão de nascimento de cada filho | Se houver filhos (um item por filho) | Quantidade de certidões = filhos cadastrados |
| D08 | Minuta da partilha de bens | Se houver bens | Enviada junto com os documentos (passo 4) |

O modelo cobre só a partilha de bens. A certidão de nascimento (D06) entra porque consta da lista de documentos; guarda, visitas e alimentos ficam fora. O ID D07 fica reservado.

**Sub-fluxo da certidão de casamento (D01) pedida ao próprio cartório.** O agente acompanha cada passo e alerta o advogado quando o próximo depende dele:

`SOLICITADA` (A pede) → `VALOR_INFORMADO` (C informa a taxa) → `PIX_RECEBIDO` (C envia a chave) → `COMPROVANTE_ENVIADO` (A envia; o agente confere o valor) → `CERTIDAO_RECEBIDA` (D01 = `ENVIADO`)

### 5.2 Documentos dos bens (um bloco por bem cadastrado)

| ID | Tipo de bem | Documentos esperados |
| --- | --- | --- |
| B01 | Imóvel | Matrícula atualizada; carnê ou certidão do IPTU; contrato de compra e venda (se não registrado); contrato de financiamento (se financiado) |
| B02 | Veículo / moto | CRV (documento de propriedade) |
| B03 | Dinheiro / conta | Extrato ou declaração do valor |
| B04 | Investimentos | Extrato da instituição com a posição |
| B05 | Ações / participação societária | Contrato social atualizado (empresa) ou extrato da corretora (ações) |
| B06 | Joias / objetos de arte | Descrição e avaliação ou nota |

A validação automática confere se cada bem cadastrado no painel tem pelo menos um documento enviado e se o bem aparece na minuta da partilha (D08).

### 5.3 Checklist de etapas (marcos que o advogado vê no painel)

| Marco | Passo | Evidência que o agente usa |
| --- | --- | --- |
| Cartório eleito e caso cadastrado | 1 | Cadastro no painel |
| Orçamento recebido | 2 | Mensagem do cartório com valor (registrado no caso) |
| Lista de documentos recebida | 4 | Mensagem do cartório com a lista; o agente monta ou ajusta o checklist 5.1–5.2 a partir dela |
| Documentos enviados | 4 | Todos os itens obrigatórios ≥ `ENVIADO` |
| Documentação aprovada | 5–6 | Cartório confirma, ou análise sem pendência confirmada pelo advogado |
| Minuta recebida | 7 | Anexo do cartório identificado como minuta (guardado com versão: v1, v2…) |
| Minuta aprovada | 8–9 | OK do advogado na conversa |
| Guias recebidas | 11 | Cada guia registrada: tipo, valor, vencimento |
| Guias pagas e conferidas | 12 | Comprovante de cada guia com valor e data conferidos |
| Assinatura solicitada | 13 | Pedido do advogado na conversa |
| Data confirmada | 14–15 | Data, hora e modalidade propostas pelo cartório e confirmadas pelo advogado |
| Escritura assinada | — | Marcação manual do advogado no painel |

### 5.4 Controle de guias e pagamentos

Cada guia enviada pelo cartório vira um registro:

| Campo | Exemplo |
| --- | --- |
| Tipo | Emolumentos · ITCMD · ITBI · Outra |
| Valor | R$ 4.312,50 |
| Vencimento | 10/12/2026 |
| Mensagem de origem | Data/hora da mensagem do cartório |
| Status | `ABERTA` → `COMPROVANTE_ENVIADO` → `CONFERIDA` · ou `DIVERGENTE` · `VENCIDA` |

**Regras de conferência:** a guia só passa a `CONFERIDA` quando o comprovante enviado pelo advogado tem o mesmo valor da guia e foi pago até o vencimento. Valor diferente, data depois do vencimento ou beneficiário diferente gera `DIVERGENTE` e alerta `CRITICO`. Pagamentos são confirmados por essa conferência; o agente não consulta banco nem sistema do cartório.

## 6. O que o painel mostra por caso

- Estado atual, passo correspondente, **quem age** e há quantos dias úteis o caso está parado (informativo).
- Checklist 5.1–5.2 com status por item e o que falta.
- Guias: valor, vencimento, status; total pago e total em aberto.
- Versões da minuta e número de voltas.
- Linha do tempo com cada transição, alerta e mensagem de origem.
- Fila de `CONFIRMAR`: decisões que esperam o advogado.

## 7. Tabela de autorização (guia de governança)

**O que é.** O guia de implantação do OpenBot (`guia_openbot_whatsapp_governanca.md`, seção 1) exige um quadro chamado "Registro mínimo de autorização". O dev preenche esse quadro com o que o agente pode acessar, quem fala com ele, o que ele pode enviar e o que pode consultar. O guia tem uma regra dura: **campo sem resposta é proibido**, e o WhatsApp não é conectado enquanto as quatro perguntas de governança estiverem sem resposta. Hoje o quadro está todo como "Pendente".

**Por que importa aqui.** Algumas decisões deste modelo dependem de configuração no OpenBot. Uma delas é técnica de verdade: a conversa do cartório em **Read only** impede o agente de responder ao cartório. Instrução no prompt não basta, e o próprio guia avisa isso.

**Proposta de preenchimento** com o que já foi decidido. As linhas "Pendente" continuam dependendo do dev.

| Campo do guia | Proposta | Situação |
| --- | --- | --- |
| Host e sistema operacional | **AWS**, para tudo: OpenBot, painel e dados. Precisa ficar ligado para ler as mensagens e mandar o relatório das 16h | Decidido: AWS. Pendentes: região, serviços e conta/permissões |
| Número de WhatsApp e tipo | Número do próprio advogado (**My personal number**), porque a conversa com o cartório acontece nesse número | Decidido |
| Números e grupos autorizados a pedir tarefas | Só o advogado, no chat dele com o OpenBot | Decorre das decisões |
| Contatos em Read only | Só os contatos ou grupos dos cartórios com caso ativo. Nenhuma outra conversa do advogado (clientes, família) entra na lista | Decorre das decisões |
| Operadores e administradores do OpenBot | — | Pendente |
| Pastas, sistemas, integrações e contas permitidos | Conversas dos cartórios em Read only; pasta de trabalho com os anexos dos casos; integração de gravação no painel. Computer Use, scripts locais e navegador com login ficam desligados | Integração do painel precisa de autorização registrada |
| Fontes e informações permitidas para busca | Mensagens e anexos das conversas dos cartórios cadastrados e os dados do painel | Proposta: sem web aberta |
| Dados, fontes e ações proibidos | Escrever, reagir ou enviar arquivo ao cartório; ler outras conversas do advogado; enviar qualquer coisa a terceiros; pagar guias ou agendar; tratar questões sobre filhos (fora do escopo) | Decorre das decisões |
| Destinatários e tipos de mensagem permitidos | Só o WhatsApp do advogado: alertas (atenção, crítico, desvio de fluxo, confirmação) e relatório das 16h. Sem anexos e sem números de documentos pessoais | Decorre das decisões |
| Ações e envios que exigem aprovação | Nenhum envio ao cartório (é proibido, não "com aprovação"). Mudança de estado com leitura incerta espera o advogado confirmar. Concluir, suspender e cancelar só o advogado faz, no painel | Decorre das decisões |
| Provedor de IA e conta autorizados | — O provedor recebe mensagens e documentos com dados pessoais e patrimoniais das partes (LGPD) | Pendente |
| Retenção de conversas e arquivos | — | Pendente |
| Responsável, data e próxima revisão | — | Pendente |

## 8. Pontos em aberto

1. O dev preencher as linhas pendentes da tabela de autorização (seção 7): região e serviços da AWS, administradores, provedor de IA, retenção e responsável.
2. Testar se o OpenBot aciona o agente a cada mensagem nova em Read only ou se o agente precisa ler em intervalos.
