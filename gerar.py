#!/usr/bin/env python3
"""Gera o teleprompter (index.html) da VSL de 8 min do Studio Machine.

Fonte do texto: teleprompter.md (## título do bloco + uma frase por linha).
Fonte das notas de edição: VISUAL, abaixo. Rode: python3 gerar.py
"""
import html, json, re, pathlib

AQUI = pathlib.Path(__file__).parent
PPM = 145  # palavras por minuto (ajuste ao ritmo medido do Augusto)

VISUAL = {
    1: "Abre direto no Cabeção: vídeo do hub com o recibo 'quase R$ 400' carimbado e o refeito ao lado com '≤ R$ 10 · Claude + Gemini'. Em 'direção', a palavra escrita na tela. Em 'criativo, motion, vídeo e foto', 4 peças rápidas, uma de cada canal (fitas da página). Em 'Studio Machine', o logo pequeno no canto.",
    2: "Os dias da semana como cartões (SEG a SEX). Celular salvando um Reel; ChatGPT gerando algo genérico; contador de crédito zerando. Em 'curso', uma página de venda linda com a aula básica atrás. Em 'hub', o recibo dos R$ 400 de novo. Em 'vitrine', uma vitrine iluminada com a peça pronta e a direção escondida atrás de uma cortina.",
    3: "Criativos antigos (2019) e a parede de peças do projeto (fitas de filme da página). Telas de IA errando (letra torta, personagem mudando de cara). Os 3 passos entram como cartões: DIREÇÃO ANTES · TESTE BARATO · MULTIPLICA. Em 'mesa de som', a mesa do Studio Machine com três rótulos: A IA toca · O Claude regula · Você dirige.",
    4: "Logo do Studio Machine grande. A mesa com os 4 faders subindo nas cores dos canais (violeta, rosa, verde, laranja). Em 'o que eu mostro é o que eu ensino', a frase escrita.",
    5: "Fader violeta aceso. Criativo do Sérum Áurea (produto fictício da aula) montado em camadas: copy marcada, referências, 3 cores + 3 fontes, texto diagramado, imagem entrando por baixo. Duas IAs lado a lado.",
    6: "Fader rosa aceso. A skill Motion Studio na tela; Opus fazendo a peça-mãe, Sonnet multiplicando em formatos. Relógio '~1 h' com xícara de café. Trecho do erro do áudio com ruído (selo 'erro que ficou na aula'). Motions das aulas passando rápido.",
    7: "Fader verde aceso. Cabeção lado a lado com o recibo (roteiro pelo Claude, imagens e cenas no Gemini). Os 4 passos como checklist. Contador do Flow 950 → 782 (P06, selo 'plano pago do Google') com os 7 vídeos de TikTok Shop. O Vigia: relógio 'limite volta às 21:48' e a tela continuando sozinha.",
    8: "Fader laranja aceso. Antes × depois: foto de celular → foto de estúdio. Folha dos 5 ângulos. Referência do Pinterest e o resultado; Gemini × ChatGPT lado a lado. ATENÇÃO: a frase 'a foto minha que aparece nesse vídeo começou como uma foto de celular' só vale se a foto usada no vídeo for feita pelo método do Photo Studio; se não for, corte a linha.",
    9: "A mesa com os 4 canais acesos. Bônus como caixa fechada. Recibos empilhando (R$ 400, US$ 59/mês em nov/2026, 'por peça'); nenhum preço do Studio Machine na tela. CTA com o botão verde-limão.",
    10: "O Reel do almoço com as tias tocando, selo 'animado em modelo pago'. A mesa com o fader do 'instrumento caro' subindo só no fim. Print real dos insights: 20.448 visualizações, 98,2% não seguidores, 16.306 contas alcançadas (Instagram, 16/12/2026).",
    11: "Selo '7 dias de garantia' grande. Perguntas escritas na tela. O Reel salvo do bloco 2 voltando na pasta de salvos do celular. Botão verde-limão. Fecho na assinatura 'A IA executa. A direção é sua.'",
}


def ler():
    t = (AQUI / "teleprompter.md").read_text(encoding="utf-8")
    blocos = []
    for parte in re.split(r"^## ", t, flags=re.M)[1:]:
        titulo, corpo = parte.split("\n", 1)
        linhas = [l.strip() for l in corpo.strip().split("\n") if l.strip()]
        n = int(titulo.split("·")[0].strip())
        blocos.append({"n": n, "titulo": titulo.split("·", 1)[1].strip(), "linhas": linhas})
    acc = 0
    for b in blocos:
        w = sum(len(re.findall(r"[\wÀ-ú'-]+", l)) for l in b["linhas"])
        b["ini"], acc = acc / PPM * 60, acc + w
        b["fim"], b["palavras"] = acc / PPM * 60, w
    return blocos, acc


def mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def montar():
    blocos, total = ler()
    corpo = []
    for b in blocos:
        linhas = "\n".join(f'<p class="l">{html.escape(l)}</p>' for l in b["linhas"])
        corpo.append(f'''<section class="b" id="b{b["n"]}" data-n="{b["n"]}">
<header class="bh"><span class="num">{b["n"]:02d}</span><span class="tt">{html.escape(b["titulo"])}</span><span class="tm">{mmss(b["ini"])}–{mmss(b["fim"])} · {b["palavras"]} palavras</span></header>
<aside class="vis"><b>Na tela</b> {html.escape(VISUAL.get(b["n"], ""))}</aside>
{linhas}
</section>''')
    dur = f"{mmss(total / 155 * 60)} a {mmss(total / 145 * 60)}"
    pagina = MOLDE.replace("{{CORPO}}", "\n".join(corpo)).replace("{{TOTAL}}", str(total)).replace("{{DUR}}", dur)
    (AQUI / "index.html").write_text(pagina, encoding="utf-8")
    print(f"index.html gerado · {total} palavras · {dur}")


MOLDE = r'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Teleprompter · VSL Studio Machine v3 · 12 min</title>
<style>
@font-face{font-family:PolySans;src:url(../fonts/polysans-400.woff2) format("woff2");font-weight:400}
@font-face{font-family:PolySans;src:url(../fonts/polysans-600.woff2) format("woff2");font-weight:600}
@font-face{font-family:PolySans;src:url(../fonts/polysans-800.woff2) format("woff2");font-weight:800}
:root{--noite:#1f0c33;--limao:#D4FF3A;--tam:56px;--larg:1100px;--linha:50vh}
*{box-sizing:border-box}
html,body{margin:0;background:#000;color:#fff;font-family:PolySans,system-ui,sans-serif}
#barra{position:fixed;inset:0 0 auto 0;z-index:5;display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:10px 16px;background:var(--noite);border-bottom:1px solid #ffffff22;font-size:14px}
#barra b{color:var(--limao);font-weight:800;letter-spacing:.02em}
#barra button{font:inherit;background:#ffffff14;color:#fff;border:1px solid #ffffff30;border-radius:8px;padding:7px 12px;cursor:pointer}
#barra button.on{background:var(--limao);color:var(--noite);border-color:var(--limao);font-weight:600}
#barra label{display:flex;gap:6px;align-items:center;opacity:.85}
#barra input[type=range]{accent-color:var(--limao);width:120px}
#barra select{font:inherit;font-size:13px;background:#ffffff14;color:#fff;border:1px solid #ffffff30;border-radius:8px;padding:6px 8px;max-width:210px}
#barra select option{color:#000}
#ouvir.on{background:#ff8a3d;border-color:#ff8a3d;color:#1f0c33}
.l{cursor:pointer}
#barra .dica{opacity:.55;margin-left:auto;font-size:12px}
#palco{padding:var(--linha) 0 calc(120vh - var(--linha));max-width:var(--larg);margin:0 auto}
#barra.baixo{inset:auto 0 0 0;border-bottom:0;border-top:1px solid #ffffff22}
body.sem-barra #barra{display:none}
#mostrar{display:none;position:fixed;right:12px;bottom:12px;z-index:7;font:13px PolySans,sans-serif;background:#ffffff14;color:#fff;border:1px solid #ffffff30;border-radius:8px;padding:6px 10px;cursor:pointer;opacity:.5}
body.sem-barra #mostrar{display:block}
#palco.espelho{transform:scaleX(-1)}
.b{padding:0 40px;margin-bottom:1.4em}
.bh{display:flex;gap:14px;align-items:baseline;border-top:2px solid var(--limao);padding-top:14px;margin:0 0 .6em;font-size:18px;color:var(--limao)}
.bh .num{font-weight:800}.bh .tt{font-weight:600;flex:1}.bh .tm{opacity:.7;font-size:15px}
.vis{display:none;font-size:17px;line-height:1.5;background:#ffffff0d;border-left:3px solid var(--limao);padding:10px 14px;margin:0 0 1em;color:#ddd}
.vis b{color:var(--limao);margin-right:6px}
.l{font-size:var(--tam);line-height:1.32;margin:0 0 .5em;font-weight:600;opacity:.42;transition:opacity .25s}
.l.agora{opacity:1}
body.roteiro .vis{display:block}
body.roteiro .l{font-size:24px;opacity:1;font-weight:400;margin:0 0 .35em}
body.roteiro #palco{padding-top:90px}
body.roteiro #guia{display:none}
#guia{position:fixed;left:0;right:0;top:var(--linha);height:0;border-top:2px dashed #D4FF3A88;pointer-events:none;z-index:4}
#guia:before{content:"▶";position:absolute;left:6px;top:-15px;color:var(--limao);font-size:20px}
#alca{position:absolute;right:10px;top:-17px;pointer-events:auto;cursor:ns-resize;touch-action:none;user-select:none;background:var(--limao);color:var(--noite);font:600 12px PolySans,sans-serif;border-radius:20px;padding:8px 12px;opacity:.85}
#alca:hover{opacity:1}
body.rolando #alca{opacity:.25}
#prog{position:fixed;left:0;bottom:0;height:5px;}
body.barra-baixo #prog{bottom:auto;top:0}
#prog{background:var(--limao);width:0;z-index:6}
#tempo{font-variant-numeric:tabular-nums}
@media (max-width:700px){:root{--tam:36px}.b{padding:0 18px}#barra .dica{display:none}}
@media (prefers-reduced-motion:reduce){.l{transition:none}}
</style>
</head>
<body>
<div id="barra" role="toolbar" aria-label="Controles do teleprompter">
  <b>STUDIO MACHINE · VSL v3 · 12 min</b>
  <button id="play" class="on" aria-pressed="false">▶ Rolar (espaço)</button>
  <button id="ouvir" aria-pressed="false">🔊 Ouvir (O)</button>
  <label>Voz <select id="voz" aria-label="Voz"></select></label>
  <label>Fala <input id="fala" type="range" min="50" max="200" step="5" value="100" aria-label="Velocidade da voz"><span id="falav">1.0x</span></label>
  <label>Velocidade <input id="vel" type="range" min="10" max="160" value="62" aria-label="Velocidade"><span id="velv">62</span></label>
  <label>Letra <input id="tam" type="range" min="28" max="110" value="56" aria-label="Tamanho da letra"></label>
  <label>Linha de leitura <input id="lin" type="range" min="3" max="90" value="50" aria-label="Altura da linha de leitura"><span id="linv">50%</span></label>
  <button id="pos" aria-pressed="false">Barra embaixo</button>
  <button id="esconde">Esconder barra (H)</button>
  <button id="esp" aria-pressed="false">Espelhar (M)</button>
  <button id="modo" aria-pressed="false">Ver roteiro de edição</button>
  <button id="topo">Voltar ao início (R)</button>
  <span id="tempo">0:00</span>
  <span class="dica">{{TOTAL}} palavras · {{DUR}} · ↑↓ velocidade · ←→ sobe e desce a linha · 1 a 9 e 0 (=10) pulam de bloco · O ouve · com a voz ligada, ↑↓ ou + − mudam a velocidade da voz · clique numa frase para ouvir dali</span>
</div>
<div id="guia"><span id="alca" title="Arraste para subir ou descer a linha de leitura">⇕ arraste a linha</span></div>
<button id="mostrar">mostrar barra (H)</button>
<main id="palco">
{{CORPO}}
<p class="l" style="text-align:center;opacity:.6">— fim —</p>
</main>
<div id="prog"></div>
<script>
const $=s=>document.querySelector(s), palco=$('#palco'), linhas=[...document.querySelectorAll('.l')];
let rolando=false, vel=62, ult=0, acumulado=0, t0=null, gasto=0, linha=50;
const salvo=JSON.parse(localStorage.getItem('tp-sm')||'{}');
function guarda(){localStorage.setItem('tp-sm',JSON.stringify({vel,linha,tam:+$('#tam').value,voz:$('#voz').value,fala:+$('#fala').value,esp:palco.classList.contains('espelho'),baixo:$('#barra').classList.contains('baixo'),sem:document.body.classList.contains('sem-barra')}))}
const linhaPx=()=>innerHeight*linha/100;
function setLinha(v,manter){const antes=linhaPx();linha=Math.max(3,Math.min(90,Math.round(v)));document.documentElement.style.setProperty('--linha',linha+'vh');$('#lin').value=linha;$('#linv').textContent=linha+'%';if(manter)window.scrollBy(0,antes-linhaPx());if(manter&&linha<15&&!$('#barra').classList.contains('baixo'))setBaixo(true);marca();guarda()}
function passo(ts){
  if(!rolando){ult=0;return}
  if(ult){const dt=(ts-ult)/1000; acumulado+=vel*dt; if(acumulado>=1){window.scrollBy(0,Math.floor(acumulado)); acumulado-=Math.floor(acumulado)} gasto+=dt; mostraTempo()}
  ult=ts; requestAnimationFrame(passo);
}
function mostraTempo(){const s=Math.floor(gasto);$('#tempo').textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0')}
function alterna(){rolando=!rolando;document.body.classList.toggle('rolando',rolando);$('#play').textContent=rolando?'❚❚ Pausar (espaço)':'▶ Rolar (espaço)';$('#play').setAttribute('aria-pressed',rolando);if(rolando)requestAnimationFrame(passo)}
function setVel(v){vel=Math.max(10,Math.min(160,v));$('#vel').value=vel;$('#velv').textContent=vel;guarda()}
$('#play').onclick=alterna;
$('#vel').oninput=e=>setVel(+e.target.value);
$('#tam').oninput=e=>{document.documentElement.style.setProperty('--tam',e.target.value+'px');guarda()};
$('#lin').oninput=e=>setLinha(+e.target.value,true);
function setBaixo(on){$('#barra').classList.toggle('baixo',on);document.body.classList.toggle('barra-baixo',on);$('#pos').textContent=on?'Barra em cima':'Barra embaixo';$('#pos').setAttribute('aria-pressed',on);guarda()}
$('#pos').onclick=()=>setBaixo(!$('#barra').classList.contains('baixo'));
function escondeBarra(){document.body.classList.toggle('sem-barra');guarda()}
$('#esconde').onclick=escondeBarra;$('#mostrar').onclick=escondeBarra;
(()=>{const a=$('#alca');let arr=false;a.addEventListener('pointerdown',e=>{arr=true;a.setPointerCapture(e.pointerId);e.preventDefault()});a.addEventListener('pointermove',e=>{if(arr)setLinha(e.clientY/innerHeight*100,true)});const fim=()=>arr=false;a.addEventListener('pointerup',fim);a.addEventListener('pointercancel',fim)})();
$('#esp').onclick=()=>{palco.classList.toggle('espelho');const on=palco.classList.contains('espelho');$('#esp').classList.toggle('on',on);$('#esp').setAttribute('aria-pressed',on);guarda()};
$('#modo').onclick=()=>{document.body.classList.toggle('roteiro');const on=document.body.classList.contains('roteiro');$('#modo').textContent=on?'Voltar ao teleprompter':'Ver roteiro de edição';$('#modo').setAttribute('aria-pressed',on);if(on&&rolando)alterna()};
$('#topo').onclick=()=>{window.scrollTo(0,0);gasto=0;mostraTempo()};
addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT')return;
  if(e.target.tagName==='SELECT')return;
  if(e.code==='Space'){e.preventDefault();if(fala.on)paraFala();else alterna()}
  else if(e.key==='o'||e.key==='O')$('#ouvir').click();
  else if(e.key==='ArrowUp'){e.preventDefault();if(fala.on)mudaFala(10);else setVel(vel+4)}
  else if(e.key==='ArrowDown'){e.preventDefault();if(fala.on)mudaFala(-10);else setVel(vel-4)}
  else if(e.key==='+'||e.key==='='){mudaFala(10)}
  else if(e.key==='-'||e.key==='_'){mudaFala(-10)}
  else if(e.key==='m'||e.key==='M')$('#esp').click();
  else if(e.key==='h'||e.key==='H')escondeBarra();
  else if(e.key==='ArrowLeft'){e.preventDefault();setLinha(linha-2,true)}
  else if(e.key==='ArrowRight'){e.preventDefault();setLinha(linha+2,true)}
  else if(e.key==='r'||e.key==='R')$('#topo').click();
  else if(/^[0-9]$/.test(e.key)){const b=document.getElementById('b'+(e.key==='0'?'10':e.key));if(b){const rot=document.body.classList.contains('roteiro');const alvo=rot?b:b.querySelector('.l');if(fala.on){falaDe(linhas.indexOf(b.querySelector('.l')));return}window.scrollTo(0,alvo.getBoundingClientRect().top+scrollY-(rot?80:linhaPx()-4))}}
});
function marca(){
  const y=linhaPx();let melhor=null,d=1e9;
  for(const l of linhas){const r=l.getBoundingClientRect();if(r.top-4<=y&&r.bottom>=y){melhor=l;break}const dd=Math.abs(r.top-y);if(dd<d){d=dd;melhor=l}}
  linhas.forEach(l=>l.classList.toggle('agora',l===melhor));
  const max=document.documentElement.scrollHeight-innerHeight;$('#prog').style.width=(max>0?scrollY/max*100:0)+'%';
}
addEventListener('scroll',marca,{passive:true});addEventListener('resize',marca);
if(salvo.vel)setVel(salvo.vel);
if(salvo.tam){$('#tam').value=salvo.tam;document.documentElement.style.setProperty('--tam',salvo.tam+'px')}
if(salvo.esp)$('#esp').click();
if(salvo.baixo)setBaixo(true);
if(salvo.sem)document.body.classList.add('sem-barra');
setLinha(salvo.linha||50,false);
/* voz: lê frase por frase, rola até a linha de leitura e destaca */
const fala={on:false,i:0,id:0,t:null};
const temVoz='speechSynthesis' in window;
function vozes(){if(!temVoz)return;const vs=speechSynthesis.getVoices().filter(v=>/^pt/i.test(v.lang));const sel=$('#voz');const atual=sel.value||salvo.voz;
  sel.innerHTML=vs.map(v=>`<option value="${v.name}">${v.name.replace(/\s*\(.*\)/,'')} · ${v.lang}</option>`).join('');
  const pref=vs.find(v=>v.name===atual)||vs.find(v=>/Google.*Brasil/i.test(v.name))||vs.find(v=>/Luciana/.test(v.name))||vs.find(v=>/pt.BR/i.test(v.lang))||vs[0];if(pref)sel.value=pref.name}
if(temVoz){speechSynthesis.onvoiceschanged=vozes;vozes()}else{$('#ouvir').disabled=true;$('#ouvir').textContent='Sem voz neste navegador'}
function setFala(v){$('#fala').value=v;$('#falav').textContent=(v/100).toFixed(1)+'x'}
if(salvo.fala)setFala(salvo.fala);
let refala=null;
function aplicaFala(){clearTimeout(refala);refala=setTimeout(()=>{if(fala.on)falaDe(fala.i)},250)}
function mudaFala(d){setFala(Math.max(50,Math.min(200,+$('#fala').value+d)));guarda();aplicaFala()}
$('#fala').oninput=e=>{setFala(+e.target.value);guarda();aplicaFala()};
$('#voz').onchange=()=>{guarda();if(fala.on)falaDe(fala.i)};
function vaiPara(l){window.scrollTo({top:l.getBoundingClientRect().top+scrollY-(linhaPx()-4),behavior:'smooth'})}
function upd(){$('#ouvir').classList.toggle('on',fala.on);$('#ouvir').textContent=fala.on?'■ Parar voz (O)':'🔊 Ouvir (O)';$('#ouvir').setAttribute('aria-pressed',fala.on)}
function falaLinha(id){
  if(!fala.on||id!==fala.id)return;
  if(fala.i>=linhas.length-1){paraFala();return}
  const l=linhas[fala.i];vaiPara(l);
  const u=new SpeechSynthesisUtterance(l.textContent);u.lang='pt-BR';
  const v=speechSynthesis.getVoices().find(v=>v.name===$('#voz').value);if(v)u.voice=v;
  u.rate=+$('#fala').value/100;
  u.onend=()=>{if(id!==fala.id)return;const prox=linhas[fala.i+1];const pausa=prox&&prox.closest('.b')!==l.closest('.b')?800:180;fala.i++;fala.t=setTimeout(()=>falaLinha(id),pausa)};
  u.onerror=e=>{if(id!==fala.id||e.error==='interrupted'||e.error==='canceled')return;fala.i++;falaLinha(id)};
  speechSynthesis.speak(u);
}
function falaDe(i){if(!temVoz)return;if(rolando)alterna();clearTimeout(fala.t);fala.id++;speechSynthesis.cancel();fala.i=Math.max(0,i);fala.on=true;upd();const id=fala.id;setTimeout(()=>falaLinha(id),60)}
function paraFala(){fala.on=false;fala.id++;clearTimeout(fala.t);if(temVoz)speechSynthesis.cancel();upd()}
$('#ouvir').onclick=()=>fala.on?paraFala():falaDe(linhas.findIndex(l=>l.classList.contains('agora')));
linhas.forEach((l,i)=>l.addEventListener('click',()=>{if(document.body.classList.contains('roteiro'))return;falaDe(i)}));
addEventListener('beforeunload',()=>{if(temVoz)speechSynthesis.cancel()});
</script>
</body>
</html>
'''

if __name__ == "__main__":
    montar()
