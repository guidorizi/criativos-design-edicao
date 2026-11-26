#!/usr/bin/env bash
# Normaliza o áudio de um arquivo para o loudness de referência em duas passagens (vídeo copiado sem recodificação).
#
# Uso:  loudness.sh ENTRADA SAIDA [ALVO_LUFS]
#       Padrão: -14 LUFS integrado e pico verdadeiro de -1,5 dBTP
set -euo pipefail

if [[ $# -lt 2 || "$1" == "-h" || "$1" == "--help" ]]; then
  sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0
fi
entrada="$1"; saida="$2"; alvo="${3:--14}"
command -v ffmpeg >/dev/null || { echo "erro: FFmpeg não encontrado" >&2; exit 1; }
[[ -f "$entrada" ]] || { echo "erro: arquivo não encontrado: $entrada" >&2; exit 1; }

filtro="loudnorm=I=$alvo:TP=-1.5:LRA=11"
medida=$(ffmpeg -hide_banner -nostdin -i "$entrada" -af "$filtro:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
valor() { echo "$medida" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
ffmpeg -v error -nostdin -y -i "$entrada" -c:v copy \
  -af "$filtro:measured_I=$(valor input_i):measured_TP=$(valor input_tp):measured_LRA=$(valor input_lra):measured_thresh=$(valor input_thresh):offset=$(valor target_offset):linear=true,aresample=48000,aformat=channel_layouts=stereo" \
  -c:a aac -b:a 192k -movflags +faststart "$saida"
ffmpeg -hide_banner -nostdin -i "$saida" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | sed 's/^ /medido: /'
