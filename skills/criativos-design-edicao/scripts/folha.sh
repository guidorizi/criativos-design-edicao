#!/usr/bin/env bash
# Gera uma folha de quadros de um vídeo para revisão de enquadramento, texto e sobreposições.
#
# Uso:  folha.sh VIDEO [INTERVALO_SEGUNDOS] [SAIDA.jpg]
#       Padrão: um quadro a cada 2 s, saída VIDEO_folha.jpg
set -euo pipefail

if [[ $# -lt 1 || "$1" == "-h" || "$1" == "--help" ]]; then
  sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0
fi
video="$1"; intervalo="${2:-2}"; saida="${3:-${video%.*}_folha.jpg}"
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || { echo "erro: FFmpeg não encontrado" >&2; exit 1; }
[[ -f "$video" ]] || { echo "erro: arquivo não encontrado: $video" >&2; exit 1; }

duracao=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
quadros=$(python3 -c "import math; print(max(1, math.ceil($duracao / $intervalo)))")
colunas=$(( quadros < 6 ? quadros : 6 )); linhas=$(( (quadros + colunas - 1) / colunas ))
# select mantém o instante real de cada quadro; o filtro fps carimbaria o horário da grade, adiantado em relação à imagem
base="select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,$intervalo-0.001)',scale=270:-2"
rotulo="drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6"
ffmpeg -v error -nostdin -y -i "$video" -vf "$base,$rotulo,tile=${colunas}x${linhas}:padding=6:color=white" -fps_mode passthrough -frames:v 1 -q:v 3 "$saida" 2>/dev/null \
  || ffmpeg -v error -nostdin -y -i "$video" -vf "$base,tile=${colunas}x${linhas}:padding=6:color=white" -fps_mode passthrough -frames:v 1 -q:v 3 "$saida"
echo "$saida ($quadros quadros, um a cada ${intervalo} s)"
