#!/usr/bin/env python3
"""Composição de texto atrás de uma pessoa: vídeo ao fundo, texto no meio e pessoa à frente.

A máscara (branco = pessoa) pode vir de recorte_video.py ou de um mapa de profundidade com limiar.

Exemplo:
  .venv/bin/python texto_atras.py trecho.mp4 mascara.mp4 saida.mp4 "30% OFF" --fonte fonts/Titulo.ttf --y 0.2

Requer o ambiente descrito em references/camadas.md e FFmpeg no PATH.
"""
from __future__ import annotations

import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _comum import analisador, erro, exigir, exigir_arquivo  # noqa: E402

FONTE_PADRAO = "/System/Library/Fonts/Helvetica.ttc"


def main() -> None:
    ap = analisador(__doc__)
    ap.add_argument("video", help="vídeo de fundo")
    ap.add_argument("mascara", help="vídeo da máscara (branco = pessoa)")
    ap.add_argument("saida", help="vídeo de saída (.mp4)")
    ap.add_argument("texto", help="texto a ser composto")
    ap.add_argument("--fonte", default=FONTE_PADRAO, help="arquivo de fonte .ttf/.otf (recomenda-se a fonte da marca)")
    ap.add_argument("--y", type=float, default=0.30, help="centro vertical do texto, em fração da altura (padrão: 0,30)")
    ap.add_argument("--largura", type=float, default=0.86, help="largura máxima do texto, em fração da largura (padrão: 0,86)")
    ap.add_argument("--cor", default="FFFFFF", help="cor do texto em hexadecimal (padrão: FFFFFF)")
    ap.add_argument("--suavizar-borda", type=float, default=1.2, help="desfoque da borda da máscara, em px (padrão: 1,2)")
    args = ap.parse_args()
    exigir("ffmpeg")
    for f in (args.video, args.mascara, args.fonte):
        exigir_arquivo(f)

    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    video, mascara = cv2.VideoCapture(args.video), cv2.VideoCapture(args.mascara)
    fps, largura, altura, total = video.get(cv2.CAP_PROP_FPS), int(video.get(3)), int(video.get(4)), int(video.get(7))
    if int(mascara.get(3)) != largura or int(mascara.get(4)) != altura:
        erro("o vídeo e a máscara precisam ter as mesmas dimensões")

    corpo = 400
    while True:
        fonte = ImageFont.truetype(args.fonte, corpo)
        caixa = fonte.getbbox(args.texto)
        if caixa[2] - caixa[0] <= largura * args.largura or corpo <= 20:
            break
        corpo -= 4
    camada = Image.new("RGBA", (largura, altura))
    x = (largura - (caixa[2] - caixa[0])) / 2 - caixa[0]
    y = altura * args.y - (caixa[3] + caixa[1]) / 2
    rgb = tuple(int(args.cor[i:i + 2], 16) for i in (0, 2, 4))
    ImageDraw.Draw(camada).text((x, y), args.texto, font=fonte, fill=rgb + (255,))
    texto = np.asarray(camada).astype(np.float32) / 255
    alfa_texto, cor_texto = texto[..., 3:4], texto[..., :3][..., ::-1]

    codificador = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{largura}x{altura}",
                                    "-r", str(fps), "-i", "-", "-i", args.video, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                                    "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", f"{total / fps:.3f}", args.saida], stdin=subprocess.PIPE)
    for _ in range(total):
        ok, quadro = video.read()
        ok_m, m = mascara.read()
        if not ok:
            break
        if ok_m:
            m = cv2.cvtColor(m, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
            # limiar: o primeiro quadro do SAM 2 costuma sair com confiança parcial, e o texto apareceria através da pessoa
            m = np.clip((m - 0.25) / 0.3, 0, 1)
            m = cv2.GaussianBlur(m, (0, 0), args.suavizar_borda)[..., None]
        else:
            m = np.zeros((altura, largura, 1), np.float32)
        base = quadro.astype(np.float32) / 255
        composto = base * (1 - alfa_texto) + cor_texto * alfa_texto
        composto = composto * (1 - m) + base * m
        codificador.stdin.write((np.clip(composto, 0, 1) * 255).astype(np.uint8).tobytes())
    codificador.stdin.close()
    codificador.wait()
    print(f"gravado: {args.saida} (corpo do texto: {corpo} px)")


if __name__ == "__main__":
    main()
