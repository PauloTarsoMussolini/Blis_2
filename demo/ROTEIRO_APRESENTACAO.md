# Roteiro da demonstração (5 a 7 minutos)

**Caso fictício 2026-014:** Ana Silva e Bruno Souza. Divórcio consensual com partilha de um apartamento e um carro no "Cartório Exemplo, 2º Registro Civil (fictício)". Todos os documentos e valores são inventados.

**Antes de começar**
- Abra o link da demo em tela cheia (F11). A tela fica melhor com 1280 px de largura ou mais, com três colunas.
- No seletor **IA**, deixe **Ao vivo (Bedrock)** e cole a chave de `chave_demo.txt`. A bolinha verde indica IA ao vivo.
- Se a internet ou o Bedrock falharem, troque para **Respostas gravadas**. O roteiro segue igual, com as respostas que o próprio agente de IA deu no ensaio.
- Avance com o botão **Próximo passo** ou com a seta → do teclado.

**Frase de abertura:** "O advogado conversa com o cartório pelo WhatsApp. O agente lê essa conversa, mas nunca escreve ao cartório. Ele mantém o caso organizado e avisa só o advogado."

| Passo | O que acontece | O que dizer |
| --- | --- | --- |
| 1–3 | Pedido de orçamento, valor, pedido da lista | "Cada mensagem é lida pelo agente de IA no Bedrock: veja embaixo dela o que o agente entendeu e com que certeza." |
| 4 | O cartório manda a lista em texto livre | "O checklist do painel se montou sozinho a partir de uma mensagem comum." |
| 5–7 | Documentos enviados; o cartório recusa a CNH e o IPTU; o advogado reenvia | "Ele sabe o que foi recusado e o que ainda falta." |
| **8** | O cartório escreve só **"Pode seguir."** | **Momento-chave:** "Isso é ambíguo. Em vez de adivinhar, o agente pergunta ao advogado." Clique em **1 · Sim** no chat da direita. (Se não clicar, o passo 9 gera um alerta de *desvio de fluxo*, o que também é uma boa demonstração.) |
| 9–12 | Pedido da minuta, correção da cláusula 3, minuta revisada | "As voltas da minuta são contadas; a partir da 3ª o advogado é avisado." |
| 13 | "Minuta OK. Pode enviar as guias." | "Uma mensagem, dois eventos, na ordem certa." |
| **14** | O cartório manda **duas imagens de guias** | **Momento-chave:** clique numa miniatura para ampliar. "O agente de IA leu tipo, valor e vencimento direto da imagem. Só as guias têm prazo, e o prazo é o vencimento lido delas." |
| 15 | Relógio vai para as 16h | "Todo dia útil às 16h o advogado recebe o relatório." |
| 16 | Relógio avança dois dias | Alerta de **atenção**: o ITCMD vence em 3 dias. |
| **17** | O advogado manda um comprovante com **R$ 4.132,50** | **Momento-chave:** alerta **crítico**. "Os números foram invertidos e a guia continua em aberto. O pagamento só conta quando o comprovante bate com a guia." |
| 18–19 | Comprovante correto e comprovante dos emolumentos | As guias ficam como conferidas e o caso passa para "Guias pagas". |
| 20–22 | Pedido de agendamento, proposta de data, confirmação | Etapa: "Assinatura agendada". |
| 23 | Véspera da assinatura, às 16h | Lembrete e relatório final. Para fechar, clique em **Marcar escritura assinada**. |

**Improviso (só com IA ao vivo):** no campo de mensagem, escolha o autor e escreva algo novo, por exemplo, como cartório: "Doutor, faltou a certidão de casamento atualizada." O agente registra a pendência na hora.

**Mensagens para o fechamento**
- A IA só lê e classifica. Quem decide etapa, prazo e alerta é um motor de regras auditável. Toda mudança fica na linha do tempo, com a mensagem que a causou.
- Se a leitura for duvidosa, o advogado confirma. O agente nunca adivinha.
- Governança: em produção, a conversa com o cartório fica em modo somente leitura no OpenBot, ligado ao número do advogado. Os alertas vão só para o advogado. Na demo, o canal de WhatsApp é simulado, e nenhum número real ou dado real foi usado.
- Tudo roda na AWS: CloudFront, S3, API Gateway, Lambda e o agente de IA no Amazon Bedrock.
