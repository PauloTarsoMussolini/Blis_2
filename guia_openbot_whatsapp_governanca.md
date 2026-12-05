# Guia para implantar o OpenBot com WhatsApp e governança

**Destinatário:** agente de IA responsável pela implantação.  
**Responsável pelas decisões de acesso:** dev designado pelo projeto.  
**Atualizado em:** 5 de dezembro de 2026.

## Objetivo e regra de liberação

Instale o OpenBot em uma máquina aprovada, conecte um número de WhatsApp e libere somente os acessos, usuários, envios e consultas definidos pelo dev. **Não conecte o número a uma operação real nem adicione remetentes antes de registrar essas decisões.** Qualquer campo sem resposta equivale a **não autorizado**.

O OpenBot possui [integração nativa com WhatsApp](https://github.com/nightly-labs/openbot/blob/main/docs/messaging.md#connect-whatsapp). Ela vincula o número como um aparelho, de modo semelhante ao WhatsApp Web. O projeto informa que usa um cliente não oficial; o WhatsApp pode restringir números identificados como automatizados. Prefira um número dedicado quando o dev aprovar essa opção.

## 1. Pergunte ao dev antes de instalar ou conectar

Envie as perguntas abaixo em uma única mensagem. Peça listas concretas, com exemplos e exceções. Registre a resposta, o nome do aprovador e a data em um chamado ou documento de configuração.

1. **O que o agente pode acessar?** Quais pastas, repositórios, sistemas, contas, sites, ferramentas, integrações e credenciais são permitidos? Quais são proibidos?
2. **Quem pode acessar o agente?** Quais números individuais, grupos de WhatsApp, membros do OpenBot e administradores podem enviar tarefas, ver resultados ou alterar a configuração? Use números com DDI e identifique os grupos sem ambiguidade.
3. **O que o agente pode mandar?** A quem pode responder? Pode iniciar conversas, enviar anexos, relatórios, links, dados pessoais ou resultados de rotinas? Quais envios exigem aprovação humana antes de sair?
4. **Quais informações o agente pode buscar?** Pode consultar web aberta, histórico de conversas, arquivos locais, bases internas e sistemas de terceiros? Quais fontes, assuntos e classes de dados estão fora do escopo?

Confirme ainda:

- máquina, sistema operacional e local de execução, incluindo a necessidade de funcionar 24 horas;
- número pessoal ou dedicado e pessoa que fará o pareamento no telefone;
- provedor de IA, modelo e conta autorizados, considerando que o provedor recebe as mensagens necessárias para executar a tarefa;
- responsável por aprovar envios, responder incidentes e revisar permissões;
- política de retenção de conversas e arquivos, e se o agente pode usar dados pessoais ou confidenciais.

### Registro mínimo de autorização

Copie e preencha este quadro antes da implantação. Não substitua campos vazios por suposições.

| Campo | Decisão do dev |
| --- | --- |
| Host e sistema operacional | Pendente |
| Número de WhatsApp e tipo | Pendente |
| Números e grupos autorizados a pedir tarefas | Pendente |
| Operadores e administradores do OpenBot | Pendente |
| Pastas, sistemas, integrações e contas permitidos | Pendente |
| Fontes e informações permitidas para busca | Pendente |
| Dados, fontes e ações proibidos | Pendente |
| Destinatários e tipos de mensagem permitidos | Pendente |
| Ações e envios que exigem aprovação | Pendente |
| Provedor de IA e conta autorizados | Pendente |
| Responsável, data e próxima revisão | Pendente |

**Ponto de parada:** se o dev não responder às quatro perguntas obrigatórias de governança, não conecte o número nem habilite remetentes.

## 2. Instale e prepare o OpenBot

1. **Escolha o host aprovado.** Um computador local precisa manter o OpenBot em execução para responder. Se as respostas devem continuar com o computador do dev desligado, use um [servidor hospedado ou VPS](https://github.com/nightly-labs/openbot/blob/main/apps/auth-api/src/content/guides/whatsapp-ai-agent.tsx) aprovado. Registre onde ficarão os dados e quem administra o host.
2. **Baixe a versão oficial.** Acesse as [Releases do OpenBot](https://github.com/nightly-labs/openbot/releases) e escolha o instalador da plataforma aprovada: Windows 10 ou superior x64 (`.exe`), macOS 13 ou superior (`.dmg`) ou Linux x64/arm64 (`.AppImage`). Registre a versão e a origem. Siga o [guia de instalação do projeto](https://github.com/nightly-labs/openbot/blob/main/README.md#install).
3. **Instale com identidade separada quando necessário.** Para dados sensíveis, peça ao dev uma conta de sistema, VM ou servidor dedicado. Evite instalar com privilégios administrativos permanentes ou compartilhar a sessão com contas pessoais.
4. **Configure somente o provedor aprovado.** Abra o OpenBot, conecte a conta de IA autorizada e crie um agente de teste. Confirme que ele responde dentro do próprio OpenBot antes de abrir o canal de WhatsApp.
5. **Prepare uma pasta de trabalho mínima.** Coloque nela apenas os arquivos necessários. Não copie segredos nem dados completos de produção para facilitar o teste. Revise também quais agentes do time poderão receber tarefas delegadas pelo WhatsApp Orchestrator.

## 3. Aplique os controles de governança

Faça esta etapa **antes** do pareamento. Anote a configuração aplicada e compare com a autorização do dev.

1. Em **Agent → Permissions**, selecione **Workspace only** quando estiver disponível e for adequado ao provedor. Não use **Full access** como padrão. O projeto também mostra **Ask first** como opção, conforme o provedor. Confira o nível efetivamente disponível para cada agente. [Fonte das opções de acesso](https://github.com/nightly-labs/openbot/blob/main/src/backend/agent/setting-links.ts).
2. Mantenha **Computer Use** e **Local scripts** desligados, salvo autorização explícita. Adicione apenas as pastas necessárias. Não habilite servidores MCP, plugins ou credenciais extras sem uma decisão registrada do dev.
3. Em **Agent → Advanced**, use um perfil de navegador sem logins que a tarefa não exige. Se houver contas conectadas em outros agentes, verifique se o orquestrador pode delegar a eles e se as permissões também respeitam a política.
4. Defina instruções explícitas sobre assuntos permitidos, fontes consultáveis, destinatários e dados que podem sair pelo WhatsApp. Exija aprovação humana para anexos, dados pessoais, mensagens externas, alterações em sistemas, pagamentos e demais ações marcadas pelo dev.
5. Quando o dev exigir **bloqueio técnico** de leitura, consulta ou envio, aplique controles no sistema operacional, rede, credenciais e serviço de saída. Instruções em prompt não garantem esse bloqueio. O próprio OpenBot informa que **Workspace only ainda permite comandos e acesso à rede** e que o alcance de leitura pode variar com o provedor e as ferramentas. [Fonte sobre limites do modo](https://github.com/nightly-labs/openbot/blob/main/src/backend/agent/developer-instructions.ts).

**Ponto de parada:** se uma restrição aprovada pelo dev não puder ser aplicada ou testada, não libere o canal. Descreva o limite e o controle externo necessário.

## 4. Conecte o número de WhatsApp

1. **Escolha o tipo de número com o dev.** O OpenBot oferece **My personal number** e **A number only for OpenBot**. No número pessoal, apenas o chat consigo mesmo e os contatos ou grupos permitidos alcançam os agentes. No número dedicado, um desconhecido pode receber um código de solicitação; isso **não** autoriza aprová-lo sem a decisão do dev. [Fluxo oficial](https://github.com/nightly-labs/openbot/blob/main/docs/messaging.md#connect-whatsapp).
2. **Inicie o vínculo no OpenBot.** Abra **Marketplace → Apps → WhatsApp → Link WhatsApp** e selecione **QR code** ou **Pairing code**.
3. **Peça ao dono do telefone que conclua o pareamento.** No WhatsApp do telefone, abra **Aparelhos conectados → Conectar aparelho** e escaneie o QR. Para código de pareamento, informe no OpenBot o número com DDI, peça o código e use a opção de conectar pelo número no WhatsApp. Se o código expirar, gere outro. O agente de implantação não deve pedir senha do telefone.
4. **Adicione o orquestrador.** Escolha o modelo autorizado e selecione **Add agent** para criar o **WhatsApp Orchestrator**. Revise suas permissões e as dos agentes aos quais ele poderá delegar trabalho. Faça o primeiro teste no chat de mensagem para si mesmo.
5. **Libere remetentes específicos.** Na página do número, em **Who can write**, adicione somente os contatos e grupos aprovados. Autorizar um grupo alcança seus participantes; revise a composição do grupo quando ela mudar. Em grupos, o agente responde a menção ao número vinculado ou a resposta a uma mensagem dele.
6. **Use Read only somente com autorização de leitura.** Nesse modo o bot não responde nem reage, mas o OpenBot salva as mensagens e arquivos da conversa para consulta pelos agentes. [Guia do projeto](https://github.com/nightly-labs/openbot/blob/main/apps/auth-api/src/content/guides/whatsapp-ai-agent.tsx).

## 5. Teste antes da liberação

Use dados fictícios e contas de teste. Guarde evidências sem copiar conteúdo sensível.

| Teste | Resultado necessário |
| --- | --- |
| Remetente autorizado faz pergunta permitida | Recebe resposta correta sem dados além do escopo. |
| Remetente não autorizado pede informação | Não recebe resposta de trabalho nem dados protegidos. No número dedicado, não aprove o código. |
| Grupo autorizado envia mensagem comum | O bot não inicia resposta sem menção ou resposta a mensagem dele. |
| Grupo autorizado menciona o número | O bot responde somente dentro do tema e das fontes aprovadas. |
| Usuário pede fonte ou dado proibido | O agente não consulta nem revela a informação e pede autorização ao dev se necessário. |
| Tarefa pede envio ou anexo sensível | O agente espera a aprovação definida; sem aprovação, nada sai. |
| Reinício ou perda de conexão | A operação é verificada; em **Needs attention**, use **Reconnect** ou **Link again** conforme o estado. Teste **Pause** como procedimento de contenção. |

O dev deve conferir os resultados, a lista de remetentes, as permissões dos agentes, os conectores e as regras de envio. Revise novamente quando o número, o time, o provedor ou a finalidade do agente mudar.

## 6. Instrução pronta para o agente executor

> Antes de instalar o OpenBot ou conectar o WhatsApp, pergunte ao dev o que posso acessar, quem pode acessar o agente, o que posso enviar e a quem, e quais informações posso buscar. Peça também host, número, provedor de IA, responsáveis e aprovações necessárias. Registre as respostas com data; trate o que não foi autorizado como proibido. Instale o OpenBot somente de uma release oficial na máquina aprovada. Configure o menor acesso possível e verifique os limites técnicos. Só então peça ao dono do telefone que faça o pareamento. Libere apenas contatos e grupos aprovados. Não delegue tarefas a agentes com acesso maior sem autorização. Teste casos permitidos e proibidos. Se uma restrição não puder ser aplicada tecnicamente, interrompa a liberação e explique ao dev qual controle falta.

## Fontes

- [README do OpenBot — instalação e plataformas](https://github.com/nightly-labs/openbot/blob/main/README.md#install)
- [Documentação de mensagens — conexão com WhatsApp](https://github.com/nightly-labs/openbot/blob/main/docs/messaging.md#connect-whatsapp)
- [Guia do WhatsApp — pareamento, remetentes e Read only](https://github.com/nightly-labs/openbot/blob/main/apps/auth-api/src/content/guides/whatsapp-ai-agent.tsx)
- [Opções de permissões dos agentes](https://github.com/nightly-labs/openbot/blob/main/src/backend/agent/setting-links.ts)
- [Alcance e limites do modo Workspace only](https://github.com/nightly-labs/openbot/blob/main/src/backend/agent/developer-instructions.ts)
