#!/usr/bin/env python3
"""Montagem de vídeo com fala no padrão da skill: gancho chamativo, legenda palavra a palavra e chamada final.

Comandos:
  enquadrar   alterna o enquadramento a cada emenda (1,00 e 1,06), com avanço lento dentro de cada trecho
  legendar    compõe, a partir de um roteiro em JSON:
                - gancho: a frase de efeito inteira, em bloco justificado, palavra por palavra conforme a fala;
                  palavras marcadas com * recebem degradê, brilho e aura. Com máscara de recorte, as palavras
                  comuns ficam atrás da pessoa e os destaques à frente, para nunca serem encobertos;
                - legenda em bloco justificado, cada palavra entrando no instante em que é dita;
                - chamada final (CTA) com botão, mantida até o fim do vídeo.

Os instantes de cada palavra vêm da transcrição do Whisper (--word_timestamps True) feita sobre o vídeo já cortado.
O modelo do roteiro está em assets/modelos/roteiro-video.json.

Exemplos:
  python3 montagem.py enquadrar cortado.mp4 base.mp4 --emendas 2.64 10.10 13.70
  python3 montagem.py legendar roteiro.json

Requer FFmpeg no PATH e os pacotes pillow, numpy e opencv-python
(já presentes no ambiente de scripts/camadas/requisitos.txt).
"""
from __future__ import annotations

import difflib
import json
import os
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import _FormatoPT, analisador, erro, exigir, exigir_arquivo  # noqa: E402

cv2 = np = Image = ImageDraw = ImageFilter = ImageFont = None


def carregar_dependencias() -> None:
    """Importa as bibliotecas de imagem só na execução, para que --help funcione sem elas."""
    global cv2, np, Image, ImageDraw, ImageFilter, ImageFont
    try:
        import cv2 as _cv2
        import numpy as _np
        from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F, ImageFont as _T
    except ImportError:
        erro("instale pillow, numpy e opencv-python (ver scripts/camadas/requisitos.txt)")
    cv2, np, Image, ImageDraw, ImageFilter, ImageFont = _cv2, _np, _I, _D, _F, _T

ESTILOS = ("leve", "negrito", "preco", "serifa", "gancho")
TRACK = {"leve": -0.045, "negrito": -0.055, "preco": -0.05, "serifa": -0.02, "gancho": -0.035}
FAIXA = {"leve": (46, 72), "negrito": (70, 98), "preco": (90, 120), "serifa": (76, 108)}


# ---------------------------------------------------------------- utilidades
def cor_rgb(valor) -> tuple[int, int, int]:
    if isinstance(valor, str):
        v = valor.lstrip("#")
        return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(x) for x in valor)


def sonda(video: str) -> tuple[int, int, float, int]:
    cap = cv2.VideoCapture(video)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps, n = cap.get(cv2.CAP_PROP_FPS) or 30.0, int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    return w, h, fps, n


def codificador(destino: str, w: int, h: int, fps: float, audio_de: str):
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
           "-r", f"{fps}", "-i", "-", "-i", audio_de, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "15",
           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", destino]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


# ---------------------------------------------------------------- enquadrar
def enquadrar(args) -> None:
    exigir_arquivo(args.entrada)
    w, h, fps, n = sonda(args.entrada)
    cap = cv2.VideoCapture(args.entrada)
    dur = n / fps
    emendas = sorted(e for e in args.emendas if 0 < e < dur)
    limites = [0.0] + emendas + [dur]
    out = codificador(args.saida, w, h, fps, args.entrada)
    for i in range(n):
        ok, q = cap.read()
        if not ok:
            break
        t = i / fps
        seg = sum(1 for c in emendas if t >= c)
        p = (t - limites[seg]) / max(0.5, limites[seg + 1] - limites[seg])
        z = (1.0 if seg % 2 == 0 else args.zoom) + args.avanco * p
        m = cv2.getRotationMatrix2D((w * args.centro[0], h * args.centro[1]), 0, z)
        out.stdin.write(cv2.warpAffine(q, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).tobytes())
    out.stdin.close(); out.wait()
    print(f"gravado: {args.saida} ({len(emendas)} emendas)")


# ---------------------------------------------------------------- tempos por palavra
def _norm(p: str) -> str:
    p = unicodedata.normalize("NFD", p.lower())
    return "".join(c for c in p if c.isalnum())


class Alinhador:
    """Associa cada palavra do roteiro, em ordem, à palavra falada na transcrição.
    Tolera diferenças de grafia da transcrição ("grades" → "grátis"); palavras curtas exigem correspondência exata;
    palavras do roteiro que não foram ditas herdam o instante da anterior."""

    def __init__(self, arquivo: str):
        with open(arquivo, encoding="utf-8") as f:
            d = json.load(f)
        self.falas = [(_norm(w["word"]), w["start"]) for s in d.get("segments", []) for w in s.get("words", [])]
        self.falas = [x for x in self.falas if x[0]]
        if not self.falas:
            erro("a transcrição não contém tempos por palavra (use --word_timestamps True no Whisper)")
        self.cursor = 0

    def tempo(self, palavra: str, minimo: float, maximo: float = 1e9) -> float:
        alvo = _norm(palavra)
        if not alvo:
            return minimo
        melhor, idx = 0.0, None
        for j in range(self.cursor, min(len(self.falas), self.cursor + 5)):
            if self.falas[j][1] > maximo:
                break
            if len(alvo) <= 2 or len(self.falas[j][0]) <= 2:
                r = 1.0 if alvo == self.falas[j][0] else 0.0
            else:
                r = difflib.SequenceMatcher(None, alvo, self.falas[j][0]).ratio()
            if r > melhor:
                melhor, idx = r, j
        if idx is not None and melhor >= 0.5:
            self.cursor = idx + 1
            return max(minimo, self.falas[idx][1])
        return minimo


# ---------------------------------------------------------------- tipografia e efeitos
class Tipografia:
    def __init__(self, fontes: dict, degrade: list):
        faltam = [e for e in ESTILOS if e not in fontes]
        if faltam:
            erro("roteiro sem fonte para: " + ", ".join(faltam))
        for e in ESTILOS:
            exigir_arquivo(os.path.expanduser(fontes[e]))
        self.fontes = {e: os.path.expanduser(fontes[e]) for e in ESTILOS}
        self.degrade = [np.array(cor_rgb(c), np.float32) / 255 for c in degrade]

    def largura(self, texto, estilo, tam):
        f = ImageFont.truetype(self.fontes[estilo], tam)
        return sum(f.getlength(c) for c in texto) + TRACK[estilo] * tam * (len(texto) - 1), f

    def linha(self, texto, estilo, tam, cor=(255, 255, 255)):
        """Desenha a linha com espaçamento entre letras controlado e devolve a imagem e o intervalo de cada palavra."""
        track = TRACK[estilo]
        w, f = self.largura(texto, estilo, tam)
        asc, desc = f.getmetrics()
        img = Image.new("RGBA", (int(w + tam), asc + desc + 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        x, spans, ini = tam * 0.5, [], None
        for c in texto + " ":
            if c == " ":
                if ini is not None:
                    spans.append([ini, x]); ini = None
                x += f.getlength(" ") + track * tam
                continue
            if ini is None:
                ini = x
            d.text((x, 4), c, font=f, fill=tuple(cor) + (255,))
            x += f.getlength(c) + track * tam
        cx = img.getbbox()
        img = img.crop((cx[0], cx[1], cx[2], cx[3]))
        folga = tam * 0.08
        spans = [[max(0, int(a - cx[0] - folga)), min(img.width, int(b - cx[0] + folga))] for a, b in spans]
        return img, spans

    def bloco(self, linhas, largura):
        """Tamanhos para um bloco justificado: mesma largura em todas as linhas, dentro da faixa de cada estilo."""
        por100 = [self.largura(t, e, 100)[0] / 100 for e, t in linhas]
        lo = max(w * FAIXA[e][0] for w, (e, _) in zip(por100, linhas))
        hi = min(w * FAIXA[e][1] for w, (e, _) in zip(por100, linhas))
        alvo = float(np.clip(largura, lo, hi)) if lo <= hi else (lo + hi) / 2
        return [int(np.clip(alvo / w, *FAIXA[e])) for w, (e, _) in zip(por100, linhas)]

    def destacar(self, im, brilho=None):
        """Aplica o degradê e, com `brilho` entre 0 e 1, uma faixa de luz diagonal atravessando a palavra."""
        arr = np.asarray(im).astype(np.float32) / 255
        h, w = arr.shape[:2]
        a = np.linspace(0, 1, max(2, w))[None, :, None]
        rgb = np.broadcast_to(self.degrade[0] * (1 - a) + self.degrade[-1] * a, (h, w, 3)).copy()
        if brilho is not None and 0 <= brilho <= 1:
            xs = np.arange(w)[None, :] + np.arange(h)[:, None] * 0.35
            centro = -0.3 * w + brilho * 1.6 * w
            faixa = np.clip(1 - np.abs(xs - centro) / (0.12 * w + 8), 0, 1)[..., None] * 0.75
            rgb = rgb * (1 - faixa) + faixa
        return Image.fromarray((np.dstack([rgb, arr[..., 3:4]]) * 255).astype(np.uint8), "RGBA")

    def aura(self, im, raio=22, forca=0.85):
        pad = raio * 2
        a = np.zeros((im.height + 2 * pad, im.width + 2 * pad), np.float32)
        a[pad:pad + im.height, pad:pad + im.width] = np.asarray(im.getchannel("A")).astype(np.float32) / 255
        a = np.clip(cv2.GaussianBlur(a, (0, 0), raio) * forca * 1.6, 0, forca)
        cor = (self.degrade[0] + self.degrade[-1]) / 2 * 255
        return Image.fromarray(np.dstack([np.broadcast_to(cor, a.shape + (3,)), a * 255]).astype(np.uint8), "RGBA"), pad


def entrada(t, inicio, dur=0.22):
    if t < inicio:
        return 0.0
    p = min(1.0, (t - inicio) / dur)
    return 1 - (1 - p) ** 3


def colar(camada, im, x, y, p, saida=1.0, subida=12, desfoque=5, escala=0.0):
    """Cola uma peça com entrada (desfoque, opacidade, subida e escala opcional) e saída (opacidade)."""
    p, saida = float(p), float(saida)
    if p <= 0 or saida <= 0:
        return
    li = im
    if escala and p < 1:
        s = 1 + escala * (1 - p)
        nw, nh = max(1, int(im.width * s)), max(1, int(im.height * s))
        li = im.resize((nw, nh), Image.LANCZOS)
        x -= (nw - im.width) / 2; y -= (nh - im.height) / 2
    if p < 1 and desfoque:
        li = li.filter(ImageFilter.GaussianBlur(float((1 - p) * desfoque)))
    a = p * saida
    if a < 1:
        li = li.copy(); li.putalpha(li.getchannel("A").point(lambda v: int(v * a)))
    camada.alpha_composite(li, (int(round(x)), int(round(y + (1 - p) * subida))))


def compor(frame, camada, sombra_raio=16, sombra_forca=0.55):
    a = np.asarray(camada).astype(np.float32) / 255
    if a[..., 3].max() <= 0:
        return frame
    if sombra_forca:
        s = cv2.GaussianBlur(a[..., 3], (0, 0), sombra_raio)[..., None] * sombra_forca
        frame = frame * (1 - s)
    return frame * (1 - a[..., 3:4]) + a[..., 2::-1] * a[..., 3:4]


# ---------------------------------------------------------------- legendar
def legendar(args) -> None:
    exigir_arquivo(args.roteiro)
    base_dir = os.path.dirname(os.path.abspath(args.roteiro))
    with open(args.roteiro, encoding="utf-8") as f:
        r = json.load(f)
    caminho = lambda p: p if os.path.isabs(p) else os.path.join(base_dir, os.path.expanduser(p))  # noqa: E731
    video, saida = caminho(r["video"]), caminho(r["saida"])
    exigir_arquivo(video)
    tipo = Tipografia(r["fontes"], r.get("degrade", ["#E83A8C", "#FF8056"]))
    al = Alinhador(caminho(r["transcricao"]))
    W, H, fps, N = sonda(video)
    leg = r.get("legenda", {})
    base_y, largura, espaco = leg.get("base_y", 1330) * H / 1920, leg.get("largura", 500) * W / 1080, 10

    # gancho
    g = r.get("gancho")
    pecas_gancho, mascara = [], None
    if g:
        cor = cor_rgb(g.get("cor", "#FFFFFF"))
        y, ultimo = H * g.get("topo", 0.115), 0.0
        for txt in g["linhas"]:
            palavras = txt.split()
            limpo = " ".join(p.lstrip("*") for p in palavras)
            tam = int(W * g.get("largura", 0.9) / (tipo.largura(limpo, "gancho", 100)[0] / 100))
            img, spans = tipo.linha(limpo, "gancho", tam, cor)
            branca, _ = tipo.linha(limpo, "gancho", tam)
            x0 = (W - img.width) / 2
            for (a, b), p in zip(spans, palavras):
                ultimo = al.tempo(p.lstrip("*"), ultimo, g["fim"])
                dest = p.startswith("*")
                fonte = branca if dest else img
                pecas_gancho.append((dest, fonte.crop((a, 0, b, fonte.height)), x0 + a, y, ultimo))
            y += img.height + tam * 0.10
        if g.get("mascara"):
            exigir_arquivo(caminho(g["mascara"]))
            mascara = cv2.VideoCapture(caminho(g["mascara"]))

    # cartões
    cta = r.get("cta")
    cartoes = []
    lista = r.get("cartoes", [])
    for k, c in enumerate(lista):
        ini = c["inicio"]
        fim = lista[k + 1]["inicio"] if k + 1 < len(lista) else (cta["inicio"] if cta else N / fps)
        linhas = [(x[0], x[1]) for x in c["linhas"]]
        fixos = [x[2] if len(x) > 2 else None for x in c["linhas"]]   # instante informado à mão (opcional)
        itens = []
        for (est, txt), tam, fixo in zip(linhas, tipo.bloco(linhas, largura), fixos):
            img, spans = tipo.linha(txt, est, tam)
            if est == "preco":   # preço entra inteiro, com degradê
                t0 = None
                for p in txt.split():
                    tp = al.tempo(p, ini, fim)
                    t0 = tp if t0 is None and tp > ini else t0
                itens.append((img, [(img, 0, fixo if fixo is not None else (t0 or ini), True)]))
                continue
            pecas, ultimo = [], ini
            for k, ((a, b), p) in enumerate(zip(spans, txt.split())):
                ultimo = al.tempo(p, ultimo, fim - 0.1)
                if fixo is not None and k == 0:
                    ultimo = fixo
                pecas.append((img.crop((a, 0, b, img.height)), a, ultimo, False))
            itens.append((img, pecas))
        cartoes.append((ini, fim, itens))

    # chamada final
    if cta:
        cl = [tuple(x) for x in cta["linhas"]]
        cta_imgs = [tipo.linha(t, e, s)[0] for (e, t), s in zip(cl, tipo.bloco(cl, largura))]
        bw, bh = max(i.width for i in cta_imgs), int(96 * H / 1920)
        forma = Image.new("RGBA", (bw, bh))
        ImageDraw.Draw(forma).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=(255, 255, 255, 255))
        rotulo = tipo.linha(cta["botao"], "negrito", int(40 * H / 1920), cor_rgb(cta.get("cor_texto_botao", "#FFFFFF")))[0]

    cap = cv2.VideoCapture(video)
    out = codificador(saida, W, H, fps, video)
    for i in range(N):
        ok, q = cap.read()
        if not ok:
            break
        t = i / fps
        frame = q.astype(np.float32) / 255

        if g and t < g["fim"]:
            atras, frente = Image.new("RGBA", (W, H)), Image.new("RGBA", (W, H))
            s_g = min(1.0, (g["fim"] - t) / 0.10)
            for dest, im, x, y, te in pecas_gancho:
                p = 1.0 if te <= 0.02 else entrada(t, te - 0.04, 0.20)
                if dest:
                    qb = (t - te - 0.15) / 0.55
                    au, pad = tipo.aura(im)
                    colar(frente, au, x - pad, y - pad, p * (0.75 + 0.25 * np.sin(t * 6.0)), s_g, 18, 0)
                    colar(frente, tipo.destacar(im, qb if 0 <= qb <= 1 else None), x, y, p, s_g, 18, 6, 0.25)
                else:
                    colar(atras, im, x, y, p, s_g, 18, 6, 0.15)
            comp = compor(frame, atras, sombra_forca=0)
            if mascara is not None:
                ok_m, m = mascara.read()
                if ok_m:  # limiar: o primeiro quadro do SAM 2 sai com confiança parcial
                    m = cv2.resize(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY), (W, H)).astype(np.float32) / 255
                    m = cv2.GaussianBlur(np.clip((m - 0.25) / 0.3, 0, 1), (0, 0), 1.5)[..., None]
                    comp = comp * (1 - m) + frame * m
            frame = compor(comp, frente, sombra_forca=0)

        brancas, destaques = Image.new("RGBA", (W, H)), Image.new("RGBA", (W, H))
        for ini, fim, itens in cartoes:
            if not (ini - 0.05 <= t < fim):
                continue
            s_c = min(1.0, (fim - t) / 0.12)
            y = base_y - sum(img.height for img, _ in itens) - espaco * (len(itens) - 1)
            for img, pecas in itens:
                x0 = (W - img.width) / 2
                for im, dx, te, dest in pecas:
                    p = entrada(t, te - 0.05)
                    if dest:
                        qb = (t - te - 0.2) / 0.6
                        au, pad = tipo.aura(im, 18, 0.55)
                        colar(destaques, au, x0 + dx - pad, y - pad, p, s_c, desfoque=0)
                        colar(destaques, tipo.destacar(im, qb if 0 <= qb <= 1 else None), x0 + dx, y, p, s_c, escala=0.2)
                    else:
                        colar(brancas, im, x0 + dx, y, p, s_c)
                y += img.height + espaco

        if cta and t >= cta["inicio"] - 0.05:
            ci = cta["inicio"]
            y = base_y - sum(im.height for im in cta_imgs) - espaco * (len(cta_imgs) - 1) - 40
            for k, im in enumerate(cta_imgs):
                colar(brancas, im, (W - im.width) / 2, y, entrada(t, ci + 0.10 * k, 0.3))
                y += im.height + espaco
            y += 22
            qb = ((t - ci - 0.5) % 1.4) / 0.7
            botao = tipo.destacar(forma, qb if qb <= 1 else None)
            botao.alpha_composite(rotulo, ((bw - rotulo.width) // 2, (bh - rotulo.height) // 2))
            au, pad = tipo.aura(forma, 20, 0.5)
            pb = entrada(t, ci + 0.25, 0.3)
            colar(destaques, au, (W - bw) / 2 - pad, y - pad, pb, desfoque=0)
            colar(destaques, botao, (W - bw) / 2, y, pb, escala=0.12)

        frame = compor(frame, brancas)
        frame = compor(frame, destaques, 14, 0.6)
        out.stdin.write((np.clip(frame, 0, 1) * 255).astype(np.uint8).tobytes())
    out.stdin.close(); out.wait()
    print(f"gravado: {saida}")


def main() -> None:
    ap = analisador(__doc__)
    sub = ap.add_subparsers(dest="comando", required=True, metavar="comando")

    e = sub.add_parser("enquadrar", help="alterna o enquadramento a cada emenda", formatter_class=_FormatoPT)
    e.add_argument("entrada", help="vídeo já cortado")
    e.add_argument("saida", help="vídeo de saída (.mp4)")
    e.add_argument("--emendas", type=float, nargs="*", default=[], metavar="S",
                   help="instantes das emendas em segundos (campo 'emendas' do cortes.py)")
    e.add_argument("--zoom", type=float, default=1.06, help="enquadramento dos trechos pares (padrão: 1,06)")
    e.add_argument("--avanco", type=float, default=0.025, help="aproximação lenta ao longo de cada trecho (padrão: 0,025)")
    e.add_argument("--centro", type=float, nargs=2, default=(0.5, 0.33), metavar=("X", "Y"),
                   help="ponto fixo do zoom em frações do quadro, normalmente o rosto (padrão: 0,5 0,33)")
    e.set_defaults(funcao=enquadrar)

    l = sub.add_parser("legendar", help="compõe gancho, legenda e chamada final a partir de um roteiro JSON",
                       formatter_class=_FormatoPT)
    l.add_argument("roteiro", help="roteiro em JSON (modelo em assets/modelos/roteiro-video.json)")
    l.set_defaults(funcao=legendar)

    args = ap.parse_args()
    exigir("ffmpeg")
    carregar_dependencias()
    args.funcao(args)


if __name__ == "__main__":
    main()
