#!/usr/bin/env python3
"""Segmentação e rastreamento de uma pessoa ou objeto em todo o vídeo, com SAM 2.1 (licença Apache-2.0).

O objeto é indicado por pontos no primeiro quadro, em frações da largura e da altura
(por exemplo, 0.47,0.24 corresponde à região do rosto em um enquadramento central).
Pontos negativos indicam áreas que não pertencem ao objeto.
A máscara resultante (branco = objeto) tem as mesmas dimensões e taxa de quadros do vídeo.

Exemplo:
  .venv/bin/python recorte_video.py trecho.mp4 mascara.mp4 --pontos 0.47,0.24 0.45,0.45 --negativos 0.5,0.85

Requer o ambiente descrito em references/camadas.md e FFmpeg no PATH.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _comum import analisador, erro, exigir, exigir_arquivo  # noqa: E402


def ponto(texto: str) -> tuple[float, float]:
    try:
        x, y = (float(v) for v in texto.split(","))
    except ValueError:
        erro(f"ponto inválido: {texto} (use X,Y em frações, por exemplo 0.47,0.24)")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        erro(f"ponto fora do quadro: {texto} (valores entre 0 e 1)")
    return x, y


def main() -> None:
    ap = analisador(__doc__)
    ap.add_argument("entrada", help="vídeo de entrada")
    ap.add_argument("saida", help="vídeo da máscara (.mp4)")
    ap.add_argument("--pontos", nargs="+", required=True, type=ponto, metavar="X,Y", help="pontos sobre o objeto no primeiro quadro")
    ap.add_argument("--negativos", nargs="*", default=[], type=ponto, metavar="X,Y", help="pontos que não pertencem ao objeto")
    ap.add_argument("--modelo", choices=("tiny", "small", "base-plus", "large"), default="small", help="tamanho do modelo (padrão: small)")
    args = ap.parse_args()
    exigir("ffmpeg")
    exigir_arquivo(args.entrada)

    import cv2
    import numpy as np
    import torch
    from transformers import Sam2VideoModel, Sam2VideoProcessor

    dispositivo = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    nome = f"facebook/sam2.1-hiera-{args.modelo}"
    inicio = time.time()
    modelo = Sam2VideoModel.from_pretrained(nome).to(dispositivo, dtype=torch.float32).eval()
    proc = Sam2VideoProcessor.from_pretrained(nome)

    cap = cv2.VideoCapture(args.entrada)
    fps = cap.get(cv2.CAP_PROP_FPS)
    quadros = []
    while True:
        ok, q = cap.read()
        if not ok:
            break
        quadros.append(cv2.cvtColor(q, cv2.COLOR_BGR2RGB))
    if not quadros:
        erro("não foi possível ler quadros do vídeo")
    altura, largura = quadros[0].shape[:2]

    sessao = proc.init_video_session(video=quadros, inference_device=dispositivo, dtype=torch.float32)
    coordenadas = [[x * largura, y * altura] for x, y in args.pontos + args.negativos]
    rotulos = [1] * len(args.pontos) + [0] * len(args.negativos)
    proc.add_inputs_to_inference_session(inference_session=sessao, frame_idx=0, obj_ids=1,
                                         input_points=[[coordenadas]], input_labels=[[rotulos]])
    modelo(inference_session=sessao, frame_idx=0)

    mascaras: dict[int, np.ndarray] = {}
    with torch.no_grad():
        for saida in modelo.propagate_in_video_iterator(sessao):
            m = proc.post_process_masks([saida.pred_masks], original_sizes=[[altura, largura]], binarize=False)[0]
            m = torch.sigmoid(m[0, 0]) if m.min() < 0 else m[0, 0]
            mascaras[saida.frame_idx] = m.float().cpu().numpy()

    codificador = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{largura}x{altura}",
                                    "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", args.saida],
                                   stdin=subprocess.PIPE)
    vazia = np.zeros((altura, largura))
    for i in range(len(quadros)):
        codificador.stdin.write((np.clip(mascaras.get(i, vazia), 0, 1) * 255).astype(np.uint8).tobytes())
    codificador.stdin.close()
    codificador.wait()

    cobertura = np.mean([m.mean() > 0.01 for m in mascaras.values()]) if mascaras else 0
    print(f"{len(quadros)} quadros {largura}x{altura}; objeto presente em {cobertura:.0%}; "
          f"{time.time() - inicio:.0f} s ({dispositivo}, sam2.1-{args.modelo})")


if __name__ == "__main__":
    main()
