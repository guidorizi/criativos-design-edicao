#!/usr/bin/env python3
"""Parallax 2.5D a partir de uma fotografia e de seu mapa de profundidade.

Os elementos próximos deslocam-se mais do que o fundo, produzindo sensação de volume.
Para evitar deformações nas bordas, utilize intensidade de 3 a 4% e zoom de até 6%;
acima de cerca de 5%, contornos como cabelo e orelhas começam a se esticar.

Exemplo:
  .venv/bin/python parallax.py foto.jpg foto_profundidade.png parallax.mp4 --tamanho 1080x1350

O mapa de profundidade (tons de cinza, branco = próximo) é gerado por profundidade.py.
Requer o ambiente descrito em references/camadas.md e FFmpeg no PATH.
"""
from __future__ import annotations

import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _comum import analisador, erro, exigir, exigir_arquivo  # noqa: E402


def tamanho(texto: str) -> tuple[int, int]:
    try:
        w, h = (int(v) for v in texto.lower().split("x"))
        return w, h
    except ValueError:
        erro(f"tamanho inválido: {texto} (use LARGURAxALTURA, por exemplo 1080x1920)")


def main() -> None:
    ap = analisador(__doc__)
    ap.add_argument("foto", help="fotografia original")
    ap.add_argument("profundidade", help="mapa de profundidade em tons de cinza")
    ap.add_argument("saida", help="vídeo de saída (.mp4)")
    ap.add_argument("--duracao", type=float, default=5.0, help="duração em segundos (padrão: 5)")
    ap.add_argument("--intensidade", type=float, default=0.035, help="deslocamento lateral em fração da largura (padrão: 0,035)")
    ap.add_argument("--zoom", type=float, default=0.06, help="aproximação máxima (padrão: 0,06)")
    ap.add_argument("--modo", choices=("dolly", "orbita"), default="dolly", help="dolly: aproxima e desliza; orbita: movimento circular")
    ap.add_argument("--tamanho", type=tamanho, default=(1080, 1920), help="LARGURAxALTURA da saída (padrão: 1080x1920)")
    ap.add_argument("--fps", type=int, default=30, help="quadros por segundo (padrão: 30)")
    args = ap.parse_args()
    exigir("ffmpeg")
    exigir_arquivo(args.foto)
    exigir_arquivo(args.profundidade)

    import cv2
    import numpy as np

    largura, altura = args.tamanho
    img = cv2.imread(args.foto)
    prof = cv2.imread(args.profundidade, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    escala = max(largura / img.shape[1], altura / img.shape[0]) * (1 + args.intensidade * 2 + args.zoom)
    img = cv2.resize(img, None, fx=escala, fy=escala, interpolation=cv2.INTER_LANCZOS4)
    prof = cv2.resize(prof, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    prof = cv2.GaussianBlur(cv2.bilateralFilter(prof, 9, 0.1, 9), (0, 0), 2)  # suaviza sem perder contornos

    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    y0, x0 = (h - altura) // 2, (w - largura) // 2
    codificador = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{largura}x{altura}",
                                    "-r", str(args.fps), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                                    "-movflags", "+faststart", args.saida], stdin=subprocess.PIPE)
    n = max(2, int(args.duracao * args.fps))
    peso = prof - 0.5  # próximo (> 0,5) desloca-se em um sentido; distante, no outro
    for i in range(n):
        t = i / (n - 1)
        suave = 0.5 - 0.5 * np.cos(np.pi * t)
        if args.modo == "orbita":
            dx = np.sin(2 * np.pi * t) * args.intensidade * w
            dy = (np.cos(2 * np.pi * t) - 1) * args.intensidade * 0.5 * h
            z = 1 + args.zoom * 0.5
        else:
            dx, dy, z = (suave - 0.5) * args.intensidade * w, 0.0, 1 + args.zoom * suave
        fator = 1 + (z - 1) * (0.4 + 0.6 * prof)
        mx = (cx + (xx - cx) / fator - dx * peso).astype(np.float32)
        my = (cy + (yy - cy) / fator - dy * peso).astype(np.float32)
        quadro = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        codificador.stdin.write(np.ascontiguousarray(quadro[y0:y0 + altura, x0:x0 + largura]).tobytes())
    codificador.stdin.close()
    codificador.wait()
    print(f"gravado: {args.saida} ({n} quadros, {largura}x{altura})")


if __name__ == "__main__":
    main()
