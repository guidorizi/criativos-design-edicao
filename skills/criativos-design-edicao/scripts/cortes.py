#!/usr/bin/env python3
"""Remoção de pausas em gravações de fala, sem comprometer consoantes.

A energia é medida em janelas de 20 ms em duas bandas:
  - banda cheia, para a voz em geral;
  - acima de 3 kHz, onde se concentram fricativas como "s", "ch" e "f", que em banda cheia ficam próximas do ruído.
Um trecho é considerado silêncio apenas quando as duas bandas estão próximas do nível de ruído da própria gravação.
Pausas menores que --pausa-minima são mantidas, e cada trecho de fala recebe --folga de cada lado.

Com --palavras (transcrição do Whisper com tempos por palavra), os trechos passam a ser definidos pela fala:
som sem palavras (manuseio de produto, embalagem, respiração, ruído de fundo) também é removido. A energia
é usada apenas para ajustar as bordas de cada trecho, preservando o início e o fim das consoantes.
Recomendado sempre que houver ação com objetos durante a gravação.

Exemplos:
  python3 cortes.py bruto.mov                      lista os trechos de fala (JSON) e um resumo
  python3 cortes.py bruto.mov --saida voz.wav      grava apenas o áudio editado
  python3 cortes.py bruto.mov --saida editado.mp4  grava vídeo e áudio editados
  whisper bruto.mov --model small --language pt --word_timestamps True --output_format json
  python3 cortes.py bruto.mov --palavras bruto.json --saida editado.mp4

Requer FFmpeg no PATH.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import analisador, exigir, exigir_arquivo, ler_pcm, rms_db  # noqa: E402

TAXA = 16000


def energia(arquivo: str, filtro: str, janela: float) -> list[float]:
    a = ler_pcm(arquivo, filtro, TAXA)
    n = int(TAXA * janela)
    return [rms_db(a[i:i + n]) for i in range(0, len(a) - n + 1, n)]


def nivel_de_ruido(valores: list[float], percentil: float = 0.10) -> float:
    ordenados = sorted(valores)
    return ordenados[int(len(ordenados) * percentil)]


def mapa_de_som(arquivo: str, janela: float, margem_db: float) -> tuple[list[bool], list[bool], tuple[float, float]]:
    """Retorna, por janela, (a) se há som acima do ruído em banda cheia ou aguda e (b) se há voz nítida.

    Voz nítida é a energia entre 200 Hz e 3,5 kHz a menos de 14 dB do nível típico da fala da gravação. Serve para
    localizar o início real de cada frase, que a transcrição costuma antecipar depois de uma pausa.
    """
    cheia = energia(arquivo, "highpass=f=70", janela)
    aguda = energia(arquivo, "highpass=f=3000", janela)
    voz = energia(arquivo, "highpass=f=200,lowpass=f=3500", janela)
    n = min(len(cheia), len(aguda), len(voz))
    lim_c = nivel_de_ruido(cheia[:n]) + margem_db
    lim_a = nivel_de_ruido(aguda[:n]) + margem_db
    som = [cheia[i] > lim_c or aguda[i] > lim_a for i in range(n)]
    ativos = sorted(voz[i] for i in range(n) if som[i])
    nivel_fala = ativos[int(len(ativos) * 0.75)] if ativos else max(voz[:n])
    nitida = [voz[i] > nivel_fala - 14 for i in range(n)]
    # início de frase: voz forte (até 10 dB abaixo do nível típico) mantida por 60 ms, para ignorar estalos isolados
    forte = [voz[i] > nivel_fala - 10 for i in range(n)]
    inicio = [all(forte[i:i + 3]) for i in range(n)]
    return som, (nitida, inicio), (lim_c, lim_a)


def unir(trechos: list[list[float]], pausa_minima: float) -> list[list[float]]:
    unidos: list[list[float]] = []
    for t in sorted(trechos):
        if unidos and t[0] - unidos[-1][1] < pausa_minima:
            unidos[-1][1] = max(unidos[-1][1], t[1])
        else:
            unidos.append(list(t))
    return unidos


def trechos_por_palavras(som: list[bool], voz: tuple[list[bool], list[bool]], janela: float, arquivo_palavras: str, pausa_minima: float,
                         folga: float, ajuste: float = 0.12) -> list[list[float]]:
    """Trechos definidos pela transcrição, com bordas ajustadas pela energia.

    Palavras separadas por menos de pausa_minima formam um trecho. Início: o primeiro instante de voz forte entre
    0,15 s antes da marcação e o fim da primeira palavra (a transcrição antecipa o início depois de pausas), recuando
    até `ajuste` segundos enquanto houver som, para incluir o ataque. Fim: o último instante de voz nítida da última
    palavra, avançando até `ajuste` segundos enquanto houver som em banda cheia ou aguda, para preservar fricativas.
    """
    with open(arquivo_palavras, encoding="utf-8") as f:
        dados = json.load(f)
    palavras = [[w["start"], w["end"]] for seg in dados.get("segments", []) for w in seg.get("words", [])]
    if not palavras:
        raise SystemExit("erro: a transcrição não contém tempos por palavra (use --word_timestamps True no Whisper)")
    nitida, inicio = voz
    n, passo = len(som), max(1, int(round(ajuste / janela)))
    q = lambda t: min(n - 1, max(0, int(t / janela)))  # noqa: E731

    grupos: list[list[list[float]]] = []
    for p in palavras:
        if grupos and p[0] - grupos[-1][-1][1] < pausa_minima:
            grupos[-1].append(p)
        else:
            grupos.append([p])

    trechos = []
    for g in grupos:
        ini, fim = g[0][0], g[-1][1]
        a = next((j for j in range(q(ini - 0.15), q(g[0][1]) + 1) if inicio[j]), q(ini))
        limite = max(0, a - passo)
        while a > limite and som[a - 1]:
            a -= 1
        b = next((j for j in range(q(fim + ajuste), q(max(g[-1][0], fim - 0.4)) - 1, -1) if nitida[j]), q(fim))
        limite = min(n - 1, b + passo)
        while b < limite and som[b + 1]:
            b += 1
        if b > a:
            trechos.append([max(0.0, a * janela - folga), min(n * janela, (b + 1) * janela + folga)])
    # emendas que removeriam menos de 0,1 s só criariam um salto de imagem
    return unir(trechos, 0.10)


def trechos_de_fala(arquivo: str, janela: float, margem_db: float, pausa_minima: float, folga: float) -> tuple[list[list[float]], float, tuple[float, float]]:
    som, _, (lim_c, lim_a) = mapa_de_som(arquivo, janela, margem_db)
    n = len(som)

    trechos: list[list[float]] = []
    i = 0
    while i < n:
        if som[i]:
            k = i
            while k < n and som[k]:
                k += 1
            trechos.append([max(0.0, i * janela - folga), min(n * janela, k * janela + folga)])
            i = k
        else:
            i += 1

    return unir(trechos, pausa_minima), n * janela, (lim_c, lim_a)


def gravar(arquivo: str, trechos: list[list[float]], destino: str, fade: float) -> None:
    video = not destino.lower().endswith(".wav")
    entradas: list[str] = []
    filtro = ""
    for k, (ini, fim) in enumerate(trechos):
        d = fim - ini
        entradas += ["-ss", f"{ini:.4f}", "-t", f"{d:.4f}", "-i", arquivo]
        filtro += (f"[{k}:a]aformat=channel_layouts=mono,aresample=48000,afade=t=in:d={fade},"
                   f"afade=t=out:st={max(0.0, d - fade):.4f}:d={fade},apad,atrim=0:{d:.4f}[a{k}];")
        if video:
            filtro += f"[{k}:v]setpts=PTS-STARTPTS,trim=duration={d:.4f}[v{k}];"
    filtro += "".join(f"[v{k}][a{k}]" if video else f"[a{k}]" for k in range(len(trechos)))
    filtro += f"concat=n={len(trechos)}:v={1 if video else 0}:a=1" + ("[v][a]" if video else "[a]")
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", *entradas, "-filter_complex", filtro]
    if video:
        cmd += ["-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    else:
        cmd += ["-map", "[a]"]
    subprocess.run(cmd + [destino], check=True)


def main() -> None:
    ap = analisador(__doc__)
    ap.add_argument("entrada", help="arquivo de vídeo ou áudio")
    ap.add_argument("--saida", help="destino: .wav (somente áudio) ou .mp4/.mov (vídeo e áudio)")
    ap.add_argument("--palavras", metavar="JSON", help="transcrição do Whisper com tempos por palavra; remove também som sem fala")
    ap.add_argument("--ajuste", type=float, default=0.12, help="com --palavras: quanto cada borda pode se mover pela energia, em segundos (padrão: 0,12)")
    ap.add_argument("--janela", type=float, default=0.02, help="janela de medição em segundos (padrão: 0,02)")
    ap.add_argument("--margem", type=float, default=8.0, help="dB acima do ruído considerados som (padrão: 8)")
    ap.add_argument("--pausa-minima", type=float, default=0.30, help="pausa mínima a remover, em segundos (padrão: 0,30)")
    ap.add_argument("--folga", type=float, default=0.10, help="folga antes e depois de cada trecho, em segundos (padrão: 0,10)")
    ap.add_argument("--fade", type=float, default=0.012, help="fade de áudio nas emendas, em segundos (padrão: 0,012)")
    args = ap.parse_args()
    exigir("ffmpeg")
    exigir_arquivo(args.entrada)

    if args.palavras:
        exigir_arquivo(args.palavras)
        som, nitida, limiares = mapa_de_som(args.entrada, args.janela, args.margem)
        total = len(som) * args.janela
        trechos = trechos_por_palavras(som, nitida, args.janela, args.palavras, args.pausa_minima, args.folga, args.ajuste)
    else:
        trechos, total, limiares = trechos_de_fala(args.entrada, args.janela, args.margem, args.pausa_minima, args.folga)
    fala = sum(f - i for i, f in trechos)
    print(json.dumps({
        "trechos": [[round(i, 3), round(f, 3)] for i, f in trechos],
        "duracao_original": round(total, 2),
        "duracao_editada": round(fala, 2),
        "emendas": [round(sum(f - i for i, f in trechos[:k + 1]), 3) for k in range(len(trechos) - 1)],
        "limiares_db": [round(limiares[0], 1), round(limiares[1], 1)],
    }, ensure_ascii=False))
    print(f"{len(trechos)} trechos de fala; {total:.1f} s → {fala:.1f} s", file=sys.stderr)

    if args.saida and trechos:
        gravar(args.entrada, trechos, args.saida, args.fade)
        print(f"gravado: {args.saida}", file=sys.stderr)


if __name__ == "__main__":
    main()
