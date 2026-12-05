// Percorre o roteiro chamando a API, aplica o motor de regras e grava as respostas da IA.
// Uso: node gravar.mjs <url-base> <chave> [saida.json]
// Ex.: node gravar.mjs http://localhost:8765 local ../site/respostas_gravadas.json
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = dirname(fileURLToPath(import.meta.url));
const site = join(aqui, '..', 'site');
const Motor = createRequire(import.meta.url)(join(site, 'motor.js'));
const [base, chave, saida] = process.argv.slice(2);
if (!base || !chave) { console.error('uso: node gravar.mjs <url-base> <chave> [saida.json]'); process.exit(1); }

const roteiro = JSON.parse(readFileSync(join(site, 'roteiro.json'), 'utf8'));
const caso = Motor.novoCaso(roteiro);
const respostas = {};
const mostrar = alertas => alertas.forEach(a => console.log(`   [${a.nivel}] ${a.texto}`));

for (const p of roteiro.passos) {
  if (p.tipo === 'relogio') {
    console.log(`\n${p.id} relógio → ${p.quando}`);
    mostrar(Motor.avancarRelogio(caso, p.quando));
    if (p.quando.endsWith('16:00')) console.log(Motor.relatorio(caso).replace(/^/gm, '   | '));
    continue;
  }
  mostrar(Motor.avancarRelogio(caso, p.quando));
  const imagens = (p.imagens || []).map(arq => ({
    nome: arq.split('/').pop(), formato: 'png', base64: readFileSync(join(site, arq)).toString('base64')
  }));
  const corpo = { contexto: Motor.contexto(caso), mensagem: Motor.montarMensagem(p, imagens) };
  const r = await fetch(`${base}/api/interpretar`, {
    method: 'POST', headers: { 'content-type': 'application/json', 'x-demo-key': chave }, body: JSON.stringify(corpo)
  });
  const res = await r.json();
  if (!r.ok) { console.error(`${p.id} falhou (${r.status}):`, res); process.exit(2); }
  respostas[p.id] = res;
  console.log(`\n${p.id} ${p.autor}: ${p.texto}`);
  console.log(`   IA (${res._meta?.ms} ms): ${res.resumo}`);
  res.eventos.forEach(e => console.log(`   → ${e.tipo} ${Math.round(e.certeza * 100)}% ${JSON.stringify(Object.fromEntries(Object.entries(e).filter(([k]) => !['tipo', 'certeza', 'motivo'].includes(k))))}`));
  mostrar(Motor.aplicarResultado(caso, res, p.id));
  caso.pendentes.filter(x => x.aberta).forEach(x => { console.log('   (apresentador responde: sim)'); mostrar(Motor.responder(caso, x.id, true)); });
  console.log(`   estado: ${caso.estado}`);
}
console.log('\nchecklist:', caso.checklist);
console.log('guias:', caso.guias.map(g => `${g.tipo} ${g.valor} ${g.vencimento} ${g.status}`));
if (saida) { writeFileSync(saida, JSON.stringify(respostas, null, 1)); console.log('gravado em', saida); }
