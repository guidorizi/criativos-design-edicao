"""Funções compartilhadas pelos scripts da skill: dependências, leitura de áudio e medidas.

Este módulo usa apenas a biblioteca padrão do Python e o FFmpeg instalado no sistema.
"""
from __future__ import annotations

import argparse
import array
import math
import os
import shutil
import subprocess
import sys
from typing import Iterable

AUDIO_EXT = (".wav", ".mp3", ".aif", ".aiff", ".m4a", ".ogg", ".flac", ".caf")
VIDEO_EXT = (".mp4", ".mov", ".webm", ".m4v", ".mkv")


def erro(msg: str, codigo: int = 1) -> None:
    """Escreve uma mensagem de erro padronizada e encerra o script."""
    print(f"erro: {msg}", file=sys.stderr)
    raise SystemExit(codigo)


def exigir(*programas: str) -> None:
    """Interrompe com uma mensagem clara se algum programa externo não estiver instalado."""
    faltando = [p for p in programas if shutil.which(p) is None]
    if faltando:
        erro(f"programa(s) não encontrado(s) no PATH: {', '.join(faltando)}. Instale-os antes de continuar.")


def exigir_arquivo(caminho: str) -> str:
    """Retorna o caminho se o arquivo existir; caso contrário, encerra com erro."""
    if not os.path.isfile(caminho):
        erro(f"arquivo não encontrado: {caminho}")
    return caminho


def ler_pcm(arquivo: str, filtro: str | None = None, taxa: int = 22050) -> array.array:
    """Decodifica o áudio de um arquivo em amostras mono de 16 bits, opcionalmente filtradas."""
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", arquivo, "-vn", "-ac", "1", "-ar", str(taxa)]
    if filtro:
        cmd += ["-af", filtro]
    cmd += ["-f", "s16le", "-"]
    amostras = array.array("h")
    amostras.frombytes(subprocess.run(cmd, capture_output=True, check=False).stdout)
    return amostras


def rms_db(amostras: Iterable[int]) -> float:
    """Nível RMS em dBFS de um conjunto de amostras de 16 bits."""
    a = list(amostras)
    if not a:
        return -120.0
    return 10 * math.log10(sum(x * x for x in a) / len(a) / 32768 ** 2 + 1e-12)


class _FormatoPT(argparse.RawDescriptionHelpFormatter):
    """Formatador de ajuda com rótulos em português."""

    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, prefix="uso: " if prefix is None else prefix)

    def start_section(self, heading):
        traducao = {"positional arguments": "argumentos", "options": "opções", "optional arguments": "opções"}
        return super().start_section(traducao.get(heading, heading))


class _AnalisadorPT(argparse.ArgumentParser):
    """ArgumentParser com mensagens de erro em português."""

    _TRADUCOES = (
        ("the following arguments are required", "argumentos obrigatórios ausentes"),
        ("unrecognized arguments", "argumentos não reconhecidos"),
        ("invalid choice", "opção inválida"),
        ("invalid", "inválido"),
        ("expected one argument", "requer um valor"),
    )

    def error(self, message: str) -> None:
        for original, traducao in self._TRADUCOES:
            message = message.replace(original, traducao)
        self.print_usage(sys.stderr)
        erro(message, 2)


def analisador(descricao: str) -> argparse.ArgumentParser:
    """Cria um analisador de argumentos com ajuda e mensagens em português."""
    p = _AnalisadorPT(description=descricao, formatter_class=_FormatoPT, add_help=False)
    p.add_argument("-h", "--help", action="help", help="mostra esta ajuda e encerra")
    return p
