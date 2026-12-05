/* Motor de regras do caso: estados, checklist, guias, alertas e relatório.
   A IA só classifica mensagens; quem muda estado, confere guias e decide alertas é este código.
   Roda no navegador (window.Motor) e no Node (module.exports). */
(function (raiz) {
  'use strict';

  const LIMIAR = 0.75;

  // id, nome, quem age (A advogado, C cartório, M ninguém), passo, fase
  const ESTADOS = [
    ['CASO_ABERTO', 'Caso aberto', 'A', 'P1', 0],
    ['ORCAMENTO_SOLICITADO', 'Orçamento pedido', 'C', 'P2', 0],
    ['ORCAMENTO_RECEBIDO', 'Orçamento recebido', 'A', 'P2–3', 0],
    ['LISTA_DOCS_SOLICITADA', 'Lista pedida', 'C', 'P3', 0],
    ['DOCS_EM_PREPARACAO', 'Preparando docs', 'A', 'P4', 1],
    ['DOCS_EM_ANALISE', 'Docs em análise', 'C', 'P5', 1],
    ['DOCS_PENDENTES', 'Docs pendentes', 'A', 'P5–6', 1],
    ['DOCS_APROVADOS', 'Docs aprovados', 'A', 'P6–7', 1],
    ['MINUTA_SOLICITADA', 'Minuta pedida', 'C', 'P7', 2],
    ['MINUTA_EM_REVISAO', 'Minuta em revisão', 'A', 'P8, P10', 2],
    ['MINUTA_EM_AJUSTE', 'Minuta em ajuste', 'C', 'P9', 2],
    ['MINUTA_APROVADA', 'Minuta aprovada', 'A', 'P9–10', 2],
    ['GUIAS_SOLICITADAS', 'Guias pedidas', 'C', 'P10', 3],
    ['GUIAS_A_PAGAR', 'Guias a pagar', 'A', 'P11–12', 3],
    ['GUIAS_PAGAS', 'Guias pagas', 'A', 'P12–13', 3],
    ['ASSINATURA_SOLICITADA', 'Assinatura pedida', 'C', 'P13', 4],
    ['DATA_A_CONFIRMAR', 'Data a confirmar', 'A', 'P14–15', 4],
    ['ASSINATURA_AGENDADA', 'Assinatura agendada', 'M', 'P15', 4],
    ['CONCLUIDO', 'Concluído', 'M', '—', 4]
  ].map(([id, nome, quem, passo, fase]) => ({ id, nome, quem, passo, fase }));
  const FASES = ['Contato e orçamento', 'Documentos', 'Minuta', 'Guias e pagamento', 'Assinatura'];
  const POR_ID = Object.fromEntries(ESTADOS.map(e => [e.id, e]));

  const T = {
    CASO_ABERTO: { EV_A_PEDE_ORCAMENTO: 'ORCAMENTO_SOLICITADO' },
    ORCAMENTO_SOLICITADO: { EV_C_ENVIA_ORCAMENTO: 'ORCAMENTO_RECEBIDO', EV_A_PEDE_LISTA_DOCS: 'LISTA_DOCS_SOLICITADA' },
    ORCAMENTO_RECEBIDO: { EV_A_PEDE_LISTA_DOCS: 'LISTA_DOCS_SOLICITADA' },
    LISTA_DOCS_SOLICITADA: { EV_C_ENVIA_LISTA_DOCS: 'DOCS_EM_PREPARACAO' },
    DOCS_EM_PREPARACAO: { EV_A_ENVIA_DOCS: 'DOCS_EM_ANALISE' },
    DOCS_EM_ANALISE: { EV_C_APONTA_PENDENCIA: 'DOCS_PENDENTES', EV_C_APROVA_DOCS: 'DOCS_APROVADOS', EV_A_PEDE_MINUTA: 'MINUTA_SOLICITADA' },
    DOCS_PENDENTES: { EV_A_ENVIA_DOCS: 'DOCS_EM_ANALISE' },
    DOCS_APROVADOS: { EV_A_PEDE_MINUTA: 'MINUTA_SOLICITADA' },
    MINUTA_SOLICITADA: { EV_C_ENVIA_MINUTA: 'MINUTA_EM_REVISAO' },
    MINUTA_EM_REVISAO: { EV_A_DEVOLVE_MINUTA: 'MINUTA_EM_AJUSTE', EV_A_APROVA_MINUTA: 'MINUTA_APROVADA' },
    MINUTA_EM_AJUSTE: { EV_C_ENVIA_MINUTA: 'MINUTA_EM_REVISAO', EV_C_RESPONDE_DUVIDAS: 'MINUTA_EM_REVISAO' },
    MINUTA_APROVADA: { EV_A_PEDE_GUIAS: 'GUIAS_SOLICITADAS' },
    GUIAS_SOLICITADAS: { EV_C_ENVIA_GUIA: 'GUIAS_A_PAGAR' },
    GUIAS_A_PAGAR: { EV_GUIAS_TODAS_CONFERIDAS: 'GUIAS_PAGAS', EV_A_PEDE_AGENDAMENTO: 'ASSINATURA_SOLICITADA' },
    GUIAS_PAGAS: { EV_A_PEDE_AGENDAMENTO: 'ASSINATURA_SOLICITADA' },
    ASSINATURA_SOLICITADA: { EV_C_PROPOE_DATA: 'DATA_A_CONFIRMAR' },
    DATA_A_CONFIRMAR: { EV_A_RECUSA_DATA: 'ASSINATURA_SOLICITADA', EV_A_CONFIRMA_DATA: 'ASSINATURA_AGENDADA' },
    ASSINATURA_AGENDADA: { EV_PAINEL_CONCLUIR: 'CONCLUIDO' }
  };
  const DESVIO = {
    'DOCS_EM_ANALISE|EV_A_PEDE_MINUTA': 'A minuta foi pedida antes de o cartório aprovar a documentação.',
    'GUIAS_A_PAGAR|EV_A_PEDE_AGENDAMENTO': 'O agendamento foi pedido com guia ainda em aberto.'
  };
  const NOMES_EV = {
    EV_A_PEDE_ORCAMENTO: 'pediu orçamento', EV_C_ENVIA_ORCAMENTO: 'informou o orçamento',
    EV_A_PEDE_LISTA_DOCS: 'pediu a lista de documentos', EV_C_ENVIA_LISTA_DOCS: 'enviou a lista de documentos',
    EV_A_ENVIA_DOCS: 'enviou documentos', EV_C_APONTA_PENDENCIA: 'apontou pendências',
    EV_C_APROVA_DOCS: 'aprovou a documentação', EV_A_PEDE_MINUTA: 'pediu a minuta',
    EV_C_ENVIA_MINUTA: 'enviou a minuta', EV_C_RESPONDE_DUVIDAS: 'respondeu dúvidas da minuta',
    EV_A_DEVOLVE_MINUTA: 'devolveu a minuta com alterações', EV_A_APROVA_MINUTA: 'aprovou a minuta',
    EV_A_PEDE_GUIAS: 'pediu as guias', EV_C_ENVIA_GUIA: 'enviou guia', EV_A_ENVIA_COMPROVANTE: 'enviou comprovante',
    EV_A_PEDE_AGENDAMENTO: 'pediu agendamento', EV_C_PROPOE_DATA: 'propôs data', EV_A_CONFIRMA_DATA: 'confirmou a data',
    EV_A_RECUSA_DATA: 'recusou a data', EV_GUIAS_TODAS_CONFERIDAS: 'todas as guias conferidas',
    EV_PAINEL_CONCLUIR: 'marcou a escritura como assinada', SEM_EVENTO: 'sem efeito no fluxo'
  };
  const STATUS_OK = ['ENVIADO', 'ACEITO'];

  // ---------- datas ----------
  const pad = n => String(n).padStart(2, '0');
  function parseQuando(s) { const [d, h = '00:00'] = s.split(' '); const [y, m, dd] = d.split('-').map(Number); const [hh, mm] = h.split(':').map(Number); return new Date(y, m - 1, dd, hh, mm); }
  function parseBR(s) { const m = /(\d{1,2})\/(\d{1,2})\/(\d{4})(?:\s+(\d{1,2}):(\d{2}))?/.exec(s || ''); return m ? new Date(+m[3], +m[2] - 1, +m[1], +(m[4] || 0), +(m[5] || 0)) : null; }
  const diaBR = d => `${pad(d.getDate())}/${pad(d.getMonth() + 1)}`;
  const dataBR = d => `${diaBR(d)}/${d.getFullYear()}`;
  const horaBR = d => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
  const SEMANA = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
  const relogioBR = d => `${SEMANA[d.getDay()]} ${diaBR(d)} ${horaBR(d)}`;
  const soDia = d => new Date(d.getFullYear(), d.getMonth(), d.getDate());
  const diasCorridos = (a, b) => Math.round((soDia(b) - soDia(a)) / 864e5);
  function diasUteis(a, b) { let n = 0; const d = soDia(a); const fim = soDia(b); while (d < fim) { d.setDate(d.getDate() + 1); if (d.getDay() % 6) n++; } return n; }
  const reais = v => Number(v).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });

  // ---------- caso ----------
  function novoCaso(roteiro) {
    const agora = parseQuando(roteiro.caso.inicio);
    return {
      info: roteiro.caso, catalogo: roteiro.catalogo, estado: 'CASO_ABERTO', entrada: agora, agora,
      visitados: ['CASO_ABERTO'], checklist: {}, guias: [], orcamento: null,
      minuta: { versoes: 0, rodadas: 0 }, assinatura: null, tardia: false,
      linha: [], alertas: [], pendentes: [], enviados: {}, seq: 0
    };
  }

  function contexto(c) {
    const e = POR_ID[c.estado];
    return {
      estado_atual: `${c.estado} (${e.nome})`, hoje: dataBR(c.agora), partes: c.info.partes,
      bens: c.info.bens, filhos: c.info.filhos,
      checklist: c.catalogo.map(i => ({ id: i.id, nome: i.nome, status: c.checklist[i.id] || 'NAO_PEDIDO' })),
      guias: c.guias.map(g => ({ tipo: g.tipo, valor: g.valor, vencimento: g.vencimento, status: g.status }))
    };
  }

  function log(c, texto, tipo) { c.linha.push({ id: ++c.seq, quando: new Date(c.agora), texto, tipo: tipo || 'info' }); }

  function alerta(c, nivel, texto, chave, extra) {
    const k = chave ? `${chave}|${dataBR(c.agora)}` : null;
    if (k && nivel !== 'CRITICO' && c.enviados[k]) return null;
    if (k && nivel === 'CRITICO' && c.enviados[k] === texto) return null;
    if (k) c.enviados[k] = texto;
    const a = Object.assign({ id: ++c.seq, nivel, texto, quando: new Date(c.agora) }, extra || {});
    c.alertas.push(a);
    return a;
  }

  function mudarEstado(c, para, motivo) {
    const de = c.estado;
    c.estado = para; c.entrada = new Date(c.agora);
    if (!c.visitados.includes(para)) c.visitados.push(para);
    log(c, `${POR_ID[de].nome} → ${POR_ID[para].nome} (${motivo})`, 'estado');
  }

  function transicao(c, tipo) {
    const para = (T[c.estado] || {})[tipo];
    if (!para) return false;
    const desvio = DESVIO[`${c.estado}|${tipo}`];
    if (desvio) alerta(c, 'DESVIO_FLUXO', desvio, `desvio:${c.estado}:${tipo}`);
    mudarEstado(c, para, NOMES_EV[tipo] || tipo);
    return true;
  }

  const faltando = c => c.catalogo.filter(i => c.checklist[i.id] && !STATUS_OK.includes(c.checklist[i.id]));
  const nomeItem = (c, id) => (c.catalogo.find(i => i.id === id) || { nome: id }).nome;

  function marcar(c, itens, status, so) {
    (itens || []).forEach(id => {
      if (!c.catalogo.some(i => i.id === id)) return;
      const atual = c.checklist[id];
      if (!so || so.includes(atual) || !atual) c.checklist[id] = status;
    });
  }

  function aplicarEvento(c, ev) {
    const t = ev.tipo;
    switch (t) {
      case 'SEM_EVENTO': log(c, `Mensagem sem efeito no fluxo: ${ev.motivo || ''}`); return;
      case 'EV_C_ENVIA_ORCAMENTO': if (ev.valor) c.orcamento = ev.valor; break;
      case 'EV_C_ENVIA_LISTA_DOCS': marcar(c, ev.itens, 'PENDENTE', []); log(c, `Checklist montado a partir da lista do cartório: ${(ev.itens || []).length} itens.`); break;
      case 'EV_A_ENVIA_DOCS': {
        marcar(c, ev.itens, 'ENVIADO', ['PENDENTE', 'RECUSADO', 'VENCIDO']);
        const falta = faltando(c);
        if (['DOCS_EM_PREPARACAO', 'DOCS_PENDENTES'].includes(c.estado) && falta.length) {
          log(c, `Documentos registrados. Ainda faltam: ${falta.map(i => i.nome).join('; ')}.`);
          return;
        }
        break;
      }
      case 'EV_C_APONTA_PENDENCIA':
        marcar(c, ev.itens, 'RECUSADO');
        if (ev.itens && ev.itens.length) log(c, `Pendências: ${ev.itens.map(id => nomeItem(c, id)).join('; ')}.`);
        if (ESTADOS.findIndex(e => e.id === c.estado) >= ESTADOS.findIndex(e => e.id === 'DOCS_APROVADOS')) {
          c.tardia = true;
          alerta(c, 'ATENCAO', `O cartório pediu documento depois da aprovação: ${(ev.itens || []).map(id => nomeItem(c, id)).join('; ')}.`, 'tardia');
          return;
        }
        break;
      case 'EV_C_APROVA_DOCS': Object.keys(c.checklist).forEach(id => { if (c.checklist[id] === 'ENVIADO') c.checklist[id] = 'ACEITO'; }); break;
      case 'EV_C_ENVIA_MINUTA': c.minuta.versoes++; log(c, `Minuta v${c.minuta.versoes} recebida.`); break;
      case 'EV_A_DEVOLVE_MINUTA':
        c.minuta.rodadas++;
        if (c.minuta.rodadas >= 3) alerta(c, 'ATENCAO', `A minuta já voltou ${c.minuta.rodadas} vezes para ajuste.`, 'rodadas');
        break;
      case 'EV_C_ENVIA_GUIA': {
        const g = ev.guia || {};
        if (!g.valor || !g.vencimento) { alerta(c, 'CONFIRMAR', 'Recebi uma guia, mas não consegui ler valor ou vencimento. Confira no painel.', 'guia-ilegivel'); return; }
        if (!c.guias.some(x => x.tipo === g.tipo && Math.abs(x.valor - g.valor) < 0.005)) {
          c.guias.push({ tipo: g.tipo || 'OUTRA', valor: g.valor, vencimento: g.vencimento, status: 'ABERTA', pago: null });
          log(c, `Guia ${g.tipo} registrada: ${reais(g.valor)}, vence ${g.vencimento}.`);
        }
        if (c.estado !== 'GUIAS_SOLICITADAS') return;
        break;
      }
      case 'EV_A_ENVIA_COMPROVANTE': conferir(c, ev.comprovante || {}); return;
      case 'EV_C_PROPOE_DATA': c.assinatura = { data_hora: ev.data_hora, modalidade: ev.modalidade, confirmada: false }; break;
      case 'EV_A_CONFIRMA_DATA': if (c.assinatura) c.assinatura.confirmada = true; break;
      case 'EV_A_RECUSA_DATA': c.assinatura = null; break;
      default: break;
    }
    if (!transicao(c, t)) log(c, `Evento "${NOMES_EV[t] || t}" registrado; não muda a etapa ${POR_ID[c.estado].nome}.`);
  }

  function conferir(c, cp) {
    if (!c.guias.length) { alerta(c, 'CONFIRMAR', 'Recebi um comprovante, mas não há guia registrada para conferir.', 'sem-guia'); return; }
    let g = c.guias.find(x => x.tipo === cp.guia_tipo && x.status !== 'CONFERIDA')
      || c.guias.filter(x => x.status !== 'CONFERIDA').sort((a, b) => Math.abs(a.valor - cp.valor) - Math.abs(b.valor - cp.valor))[0];
    if (!g) { log(c, 'Comprovante recebido, mas todas as guias já estão conferidas.'); return; }
    const venc = parseBR(g.vencimento), pago = parseBR(cp.data_pagamento);
    const valorOk = typeof cp.valor === 'number' && Math.abs(cp.valor - g.valor) < 0.005;
    const dataOk = pago && venc && soDia(pago) <= soDia(venc);
    g.pago = { valor: cp.valor, data: cp.data_pagamento };
    if (valorOk && dataOk) {
      g.status = 'CONFERIDA';
      log(c, `Guia ${g.tipo} conferida: ${reais(cp.valor)} pago em ${cp.data_pagamento}.`);
      if (c.guias.every(x => x.status === 'CONFERIDA')) transicao(c, 'EV_GUIAS_TODAS_CONFERIDAS');
    } else {
      g.status = 'DIVERGENTE';
      const motivos = [];
      if (!valorOk) motivos.push(`pago ${cp.valor != null ? reais(cp.valor) : 'valor ilegível'}, guia ${reais(g.valor)}${typeof cp.valor === 'number' ? ` (diferença ${reais(Math.abs(g.valor - cp.valor))})` : ''}`);
      if (!dataOk) motivos.push(`pago em ${cp.data_pagamento || '?'}, vencimento ${g.vencimento}`);
      alerta(c, 'CRITICO', `Comprovante da guia ${g.tipo} não confere: ${motivos.join('; ')}. A guia continua em aberto.`, `div:${g.tipo}`);
    }
  }

  // Aplica o resultado da IA para uma mensagem. Devolve os alertas novos.
  function aplicarResultado(c, resultado, msgId) {
    const antes = c.alertas.length;
    (resultado.eventos || []).forEach(ev => {
      if (ev.tipo !== 'SEM_EVENTO' && typeof ev.certeza === 'number' && ev.certeza < LIMIAR) {
        const p = { id: ++c.seq, ev, msgId, aberta: true };
        c.pendentes.push(p);
        alerta(c, 'CONFIRMAR', ev.pergunta || `A mensagem parece indicar: ${NOMES_EV[ev.tipo] || ev.tipo}. Confirma?`, null, { pendente: p.id });
        log(c, `Leitura incerta (${Math.round(ev.certeza * 100)}%): aguardando confirmação do advogado.`, 'confirmar');
      } else {
        aplicarEvento(c, ev);
      }
    });
    verificarDatas(c);
    return c.alertas.slice(antes);
  }

  function responder(c, pendenteId, sim) {
    const p = c.pendentes.find(x => x.id === pendenteId && x.aberta);
    if (!p) return [];
    p.aberta = false; p.resposta = sim;
    const antes = c.alertas.length;
    if (sim) { log(c, 'Advogado confirmou a leitura.', 'confirmar'); aplicarEvento(c, Object.assign({}, p.ev, { certeza: 1 })); }
    else log(c, 'Advogado recusou a leitura; nada foi alterado.', 'confirmar');
    verificarDatas(c);
    return c.alertas.slice(antes);
  }

  function verificarDatas(c) {
    const hoje = c.agora;
    c.guias.forEach(g => {
      if (g.status === 'CONFERIDA') return;
      const venc = parseBR(g.vencimento); if (!venc) return;
      const d = diasCorridos(hoje, venc);
      if (d < 0) { if (g.status !== 'DIVERGENTE') g.status = 'VENCIDA'; alerta(c, 'CRITICO', `A guia ${g.tipo} de ${reais(g.valor)} venceu em ${g.vencimento} sem comprovante conferido.`, `venc:${g.tipo}`); }
      else if (d === 0) alerta(c, 'CRITICO', `A guia ${g.tipo} de ${reais(g.valor)} vence HOJE (${g.vencimento}).`, `venc:${g.tipo}`);
      else if (d <= 3) alerta(c, 'ATENCAO', `A guia ${g.tipo} de ${reais(g.valor)} vence em ${d} ${d === 1 ? 'dia' : 'dias'} (${g.vencimento}).`, `venc3:${g.tipo}`);
    });
    if (c.assinatura && c.assinatura.confirmada && c.estado === 'ASSINATURA_AGENDADA') {
      const ass = parseBR(c.assinatura.data_hora); if (!ass) return;
      const du = diasUteis(hoje, ass);
      const abertos = faltando(c).length + c.guias.filter(g => g.status !== 'CONFERIDA').length + (c.tardia ? 1 : 0);
      if (du <= 2 && du >= 0 && abertos) alerta(c, 'CRITICO', `Assinatura em ${du} ${du === 1 ? 'dia útil' : 'dias úteis'} com ${abertos} pendência(s) aberta(s).`, 'ass-pend');
      if (du === 1) alerta(c, 'INFO', `Lembrete: assinatura amanhã, ${c.assinatura.data_hora.replace(/\/\d{4}/, '')}, ${c.assinatura.modalidade === 'VIRTUAL' ? 'virtual' : 'presencial'}.`, 'ass-lembrete', { whatsapp: true });
    }
  }

  function avancarRelogio(c, quando) {
    const novo = typeof quando === 'string' ? parseQuando(quando) : quando;
    if (novo > c.agora) c.agora = novo;
    const antes = c.alertas.length;
    verificarDatas(c);
    return c.alertas.slice(antes);
  }

  function relatorio(c) {
    const e = POR_ID[c.estado];
    const parado = diasUteis(c.entrada, c.agora);
    const quem = e.quem === 'A' ? 'você' : e.quem === 'C' ? 'cartório' : (c.estado === 'CONCLUIDO' ? 'ninguém' : 'ninguém, aguardando a data');
    const linhas = [`Relatório 16h · ${diaBR(c.agora)}`, '', `Caso ${c.info.id} · ${c.info.partes}`, `Etapa: ${e.nome} (${e.passo}). Quem age: ${quem}.`];
    if (c.estado !== 'CONCLUIDO') linhas.push(parado === 0 ? 'Entrou nesta etapa hoje.' : `Nesta etapa há ${parado} ${parado === 1 ? 'dia útil' : 'dias úteis'}.${e.quem === 'C' && parado >= 2 ? ' Se quiser, cobre o cartório.' : ''}`);
    const falta = faltando(c);
    linhas.push(falta.length ? `Documentos pendentes: ${falta.map(i => i.nome).join('; ')}.` : 'Documentos pendentes: nenhum.');
    const abertas = c.guias.filter(g => g.status !== 'CONFERIDA');
    if (c.guias.length) linhas.push(abertas.length ? `Guias em aberto: ${abertas.map(g => `${g.tipo} ${reais(g.valor)} vence ${g.vencimento.slice(0, 5)}${g.status === 'DIVERGENTE' ? ' (comprovante divergente)' : ''}`).join('; ')}.` : 'Guias: todas conferidas.');
    if (c.assinatura) linhas.push(`Assinatura: ${c.assinatura.data_hora} ${c.assinatura.modalidade === 'VIRTUAL' ? 'virtual' : 'presencial'}${c.assinatura.confirmada ? ', confirmada' : ', a confirmar'}.`);
    const conf = c.pendentes.filter(p => p.aberta).length;
    if (conf) linhas.push(`Confirmações aguardando você: ${conf}.`);
    return linhas.join('\n');
  }

  // Mensagem no formato que a Lambda espera. Arquivos que não são imagem vão só pelo nome.
  function montarMensagem(passo, imagens) {
    let texto = passo.texto || '';
    if (passo.arquivos && passo.arquivos.length) texto += `\n\n[Arquivos anexados: ${passo.arquivos.join(', ')}]`;
    const d = parseQuando(passo.quando);
    return { autor: passo.autor, texto, data: `${dataBR(d)} ${horaBR(d)}`, anexos: imagens || [] };
  }

  function concluir(c) { const antes = c.alertas.length; if (!transicao(c, 'EV_PAINEL_CONCLUIR')) log(c, 'Só é possível concluir com a assinatura agendada.'); return c.alertas.slice(antes); }

  const Motor = {
    LIMIAR, ESTADOS, FASES, POR_ID, NOMES_EV, novoCaso, contexto, aplicarResultado, responder,
    avancarRelogio, relatorio, concluir, verificarDatas, montarMensagem, parseQuando, relogioBR, diaBR, dataBR, horaBR, reais, diasUteis
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = Motor;
  else raiz.Motor = Motor;
})(typeof window !== 'undefined' ? window : globalThis);
