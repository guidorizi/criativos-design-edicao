#!/usr/bin/env python3
"""Estimativa de profundidade com Depth Anything V2 Small (licença Apache-2.0).

Gera um mapa em tons de cinza (branco indica proximidade) e uma versão em mapa de calor para conferência.
Em vídeo, a escala é estabilizada entre quadros e aplica-se suavização temporal para evitar cintilação.

Exemplos:
  .venv/bin/python profundidade.py foto.jpg saida/foto_profundidade.png
  .venv/bin/python profundidade.py video.mp4 saida/video_profundidade.mp4 --suavizacao 0.6

Requer o ambiente descrito em references/camadas.md e FFmpeg no PATH (para vídeo).
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _comum import analisador, exigir, exigir_arquivo  # noqa: E402

MODELO = "depth-anything/Depth-Anything-V2-Small-hf"
IMAGEM_EXT = (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff")


def main() -> None:
    ap = analisador(__doc__)
    ap.add_argument("entrada", help="fotografia ou vídeo")
    ap.add_argument("saida", help="arquivo de saída (.png para foto, .mp4 para vídeo)")
    ap.add_argument("--suavizacao", type=float, default=0.6, help="peso do quadro anterior em vídeo, de 0 a 0,9 (padrão: 0,6)")
    args = ap.parse_args()
    exigir_arquivo(args.entrada)

    import cv2
    import numpy as np
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation

    dispositivo = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    proc = AutoImageProcessor.from_pretrained(MODELO)
    modelo = AutoModelForDepthEstimation.from_pretrained(MODELO).to(dispositivo).eval()

    def estimar(rgb: "np.ndarray") -> "np.ndarray":
        x = proc(images=Image.fromarray(rgb), return_tensors="pt").to(dispositivo)
        with torch.no_grad():
            d = modelo(**x).predicted_depth
        d = torch.nn.functional.interpolate(d[:, None], size=rgb.shape[:2], mode="bicubic", align_corners=False)
        return d[0, 0].cpu().numpy()

    def normalizar(d, minimo, maximo):
        return np.clip((d - minimo) / (maximo - minimo + 1e-6), 0, 1)

    inicio = time.time()
    if args.entrada.lower().endswith(IMAGEM_EXT):
        rgb = cv2.cvtColor(cv2.imread(args.entrada), cv2.COLOR_BGR2RGB)
        d = estimar(rgb)
        cinza = (normalizar(d, np.percentile(d, 1), np.percentile(d, 99)) * 255).astype(np.uint8)
        base, ext = os.path.splitext(args.saida)
        cv2.imwrite(args.saida, cinza)
        cv2.imwrite(f"{base}_calor{ext}", cv2.applyColorMap(cinza, cv2.COLORMAP_INFERNO))
        print(f"imagem {rgb.shape[1]}x{rgb.shape[0]} processada em {time.time() - inicio:.1f} s ({dispositivo})")
        return

    exigir("ffmpeg")
    cap = cv2.VideoCapture(args.entrada)
    fps, largura, altura = cap.get(cv2.CAP_PROP_FPS), int(cap.get(3)), int(cap.get(4))
    base, ext = os.path.splitext(args.saida)

    def codificador(destino: str, pix: str, crf: str) -> subprocess.Popen:
        return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{largura}x{altura}",
                                 "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", crf, "-pix_fmt", "yuv420p", destino],
                                stdin=subprocess.PIPE)

    cinza_out, calor_out = codificador(args.saida, "gray", "14"), codificador(f"{base}_calor{ext}", "bgr24", "18")
    anterior = minimo = maximo = None
    quadros = 0
    while True:
        ok, quadro = cap.read()
        if not ok:
            break
        d = estimar(cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB))
        p1, p99 = np.percentile(d, 1), np.percentile(d, 99)
        minimo = p1 if minimo is None else minimo * 0.9 + p1 * 0.1
        maximo = p99 if maximo is None else maximo * 0.9 + p99 * 0.1
        d = normalizar(d, minimo, maximo)
        anterior = d if anterior is None else anterior * args.suavizacao + d * (1 - args.suavizacao)
        cinza = (anterior * 255).astype(np.uint8)
        cinza_out.stdin.write(cinza.tobytes())
        calor_out.stdin.write(cv2.applyColorMap(cinza, cv2.COLORMAP_INFERNO).tobytes())
        quadros += 1
    for proc_out in (cinza_out, calor_out):
        proc_out.stdin.close()
        proc_out.wait()
    duracao = time.time() - inicio
    print(f"vídeo {largura}x{altura}: {quadros} quadros em {duracao:.1f} s ({quadros / max(duracao, 1e-6):.1f} quadros/s, {dispositivo})")


if __name__ == "__main__":
    main()
