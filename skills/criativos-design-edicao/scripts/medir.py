#!/usr/bin/env python3
"""Verificação de layout de peças estáticas em HTML, medida no próprio Chrome.

Para cada arquivo, informa a menor distância entre o conteúdo e cada borda e aponta:
  - margem abaixo da pedida (--margem) ou texto fora da faixa dos stories (--topo/--base);
  - margens laterais desiguais (diferença superior a --tolerancia);
  - texto sobre um elemento marcado com a classe .m ou a menos de --respiro px dele;
  - textos sobrepostos entre si.
Considera-se conteúdo: textos, elementos .m, .cta e img.logo. Fundos e fotografias sangradas não recebem .m.
A medida utiliza a caixa tipográfica; diferenças de até cerca de 4 px em relação à letra visível são normais.

Exemplos:
  python3 medir.py peca-fe.html --margem 90
  python3 medir.py peca-st.html --margem 80 --topo 270 --base 1500

Requer Google Chrome (ou a variável CHROME). Retorna código 1 quando há apontamentos.
"""
import json
import os
import sys
import re
import subprocess
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import analisador  # noqa: E402

JS = r'''<script>document.fonts.ready.then(()=>setTimeout(()=>{const W=document.body.clientWidth,H=document.body.clientHeight,R=__RESPIRO__;let m=[1e9,1e9,1e9,1e9];const P=[];
const add=r=>{m=[Math.min(m[0],r.left),Math.min(m[1],W-r.right),Math.min(m[2],r.top),Math.min(m[3],H-r.bottom)]};
const nome=e=>(e.className&&typeof e.className=='string'?'.'+e.className.split(' ')[0]:e.tagName.toLowerCase());
const caixas=[...document.querySelectorAll('.m,.cta,img.logo')];caixas.forEach(e=>add(e.getBoundingClientRect()));
const T=[];const tw=document.createTreeWalker(document.body,4);while(tw.nextNode()){const n=tw.currentNode;if(!n.textContent.trim()||n.parentElement.closest('script,style'))continue;const g=document.createRange();g.selectNodeContents(n);for(const r of g.getClientRects()){if(r.width<1)continue;add(r);T.push({r,t:n.textContent.trim().slice(0,24),e:n.parentElement})}}
const perto=(a,b,d)=>a.left<b.right+d&&b.left<a.right+d&&a.top<b.bottom+d&&b.top<a.bottom+d;
for(const t of T)for(const c of document.querySelectorAll('.m')){if(c.contains(t.e)||t.e.contains(c))continue;const b=c.getBoundingClientRect();if(perto(t.r,b,R))P.push('texto "'+t.t+'" '+(perto(t.r,b,0)?'em cima de':'a menos de '+R+' px de')+' '+nome(c))}
for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i].r,b=T[j].r;const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left),oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(ox>4&&oy>Math.min(a.height,b.height)*0.35)P.push('"'+T[i].t+'" sobre "'+T[j].t+'"')}
document.title='MED '+JSON.stringify({W,H,m:m.map(Math.round),p:[...new Set(P)].slice(0,12)})},400))</script>'''
C = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def main():
    ap = analisador(__doc__)
    ap.add_argument("html", nargs="+", help="arquivos HTML das peças")
    ap.add_argument("--margem", type=int, default=0, help="margem mínima esperada, em px")
    ap.add_argument("--topo", type=int, default=0, help="stories: posição vertical mínima do texto (ex.: 270)")
    ap.add_argument("--base", type=int, default=0, help="stories: posição vertical máxima do texto (ex.: 1500)")
    ap.add_argument("--respiro", type=int, default=12, help="distância mínima entre texto e elemento .m, em px (padrão: 12)")
    ap.add_argument("--tolerancia", type=int, default=6, help="diferença aceitável entre margens laterais, em px (padrão: 6)")
    a = ap.parse_args()
    falhas = 0
    for f in a.html:
        t = os.path.join(os.path.dirname(os.path.abspath(f)), "._medir_" + os.path.basename(f))
        open(t, "w").write(open(f).read().replace("</body>", JS.replace("__RESPIRO__", str(a.respiro)) + "</body>"))
        try:
            o = subprocess.run([C, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--window-size=1200,1920", "--virtual-time-budget=6000",
                                "--user-data-dir=" + os.path.join(tempfile.gettempdir(), "chr-medir"), "--dump-dom", "file://" + t],
                               capture_output=True, text=True, timeout=60).stdout
        except subprocess.TimeoutExpired:
            o = ""
        finally:
            os.remove(t)
        r = re.findall(r"<title>MED ([^<]*)", o)
        if not r:
            print(f"{f}: falha na medição (o Chrome não respondeu em 60 s)"); falhas += 1; continue
        d = json.loads(r[0].replace("&quot;", '"').replace("&amp;", "&"))
        e, di, s, b = d["m"]; H = d["H"]; av = list(d["p"])
        if a.margem and min(e, di) < a.margem: av.append(f"lateral {min(e, di)} < {a.margem}")
        if a.margem and not a.topo and min(s, b) < a.margem: av.append(f"topo/base {min(s, b)} < {a.margem}")
        if a.topo and s < a.topo: av.append(f"texto acima de y {a.topo} (começa em {s})")
        if a.base and H - b > a.base: av.append(f"texto abaixo de y {a.base} (vai até {H - b})")
        if abs(e - di) > a.tolerancia: av.append(f"margens laterais desiguais ({e} × {di}); verifique se é intencional")
        falhas += bool(av)
        print(f"{f}: {d['W']}x{H}  esquerda {e}  direita {di}  topo {s}  base {b}")
        print("   " + ("\n   ".join(av) if av else "ok"))
    raise SystemExit(1 if falhas else 0)


if __name__ == "__main__":
    main()
