#!/usr/bin/env python3
"""Verificação de ritmo em vídeo com fala, antes da entrega.

Mede a energia da voz (200 Hz a 3,5 kHz) em janelas de 20 ms e aponta:
  - silêncio antes da primeira palavra (o vídeo deve começar com a pessoa falando);
  - pausas no meio da fala acima do limite (toda pausa deve ser cortada; vírgulas naturais ficam abaixo dele);
  - trecho após a última palavra maior que o necessário para a chamada final.

O código de saída é 1 quando há apontamentos, para uso em listas de verificação automáticas.

Exemplo:
  python3 verificar_fala.py final.mp4
  python3 verificar_fala.py final.mp4 --pausa-maxima 0.35 --final-maximo 2.0

Requer FFmpeg no PATH.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import analisador, exigir, exigir_arquivo, ler_pcm, rms_db  # noqa: E402

TAXA = 16000


def main() -> None:
    ap = analisador(__doc__)
    ap.add_argument("video", help="vídeo ou áudio a verificar")
    ap.add_argument("--inicio-maximo", type=float, default=0.15, help="silêncio aceito antes da primeira palavra, em segundos (padrão: 0,15)")
    ap.add_argument("--pausa-maxima", type=float, default=0.35, help="pausa aceita no meio da fala, em segundos (padrão: 0,35)")
    ap.add_argument("--final-maximo", type=float, default=2.0, help="trecho aceito após a última palavra, para a chamada final (padrão: 2,0)")
    args = ap.parse_args()
    exigir("ffmpeg")
    exigir_arquivo(args.video)

    janela = 0.02
    a = ler_pcm(args.video, "highpass=f=200,lowpass=f=3500", TAXA)
    n = int(TAXA * janela)
    v = [rms_db(a[i:i + n]) for i in range(0, len(a) - n + 1, n)]
    if not v:
        sys.exit("erro: áudio vazio")
    ordenados = sorted(v)
    limiar = ordenados[int(len(v) * 0.75)] - 14
    voz = [x > limiar for x in v]
    if not any(voz):
        sys.exit("erro: nenhuma voz detectada")
    primeira = voz.index(True) * janela
    ultima = (len(voz) - 1 - voz[::-1].index(True)) * janela
    duracao = len(v) * janela

    apontamentos = []
    if primeira > args.inicio_maximo:
        apontamentos.append(f"a fala começa em {primeira:.2f} s: corte o início para abrir já com a voz")
    i = voz.index(True)
    fim_voz = int(ultima / janela)
    while i < fim_voz:
        if not voz[i]:
            k = i
            while k < fim_voz and not voz[k]:
                k += 1
            if (k - i) * janela > args.pausa_maxima:
                apontamentos.append(f"pausa de {(k - i) * janela:.2f} s entre {i * janela:.2f} e {k * janela:.2f} s")
            i = k
        else:
            i += 1
    if duracao - ultima > args.final_maximo:
        apontamentos.append(f"{duracao - ultima:.2f} s após a última palavra: mantenha apenas o tempo da chamada final")

    print(f"duração {duracao:.2f} s; primeira voz em {primeira:.2f} s; última em {ultima:.2f} s")
    for x in apontamentos:
        print(f"  - {x}")
    print("sem apontamentos" if not apontamentos else f"{len(apontamentos)} apontamento(s)")
    sys.exit(1 if apontamentos else 0)


if __name__ == "__main__":
    main()
