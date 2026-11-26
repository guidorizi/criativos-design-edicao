#!/usr/bin/env bash
# Renderiza uma peça HTML em PNG no tamanho exato, usando o Google Chrome em modo headless.
#
# Uso:  shot.sh PECA.html FORMATO [SAIDA.png]
#       FORMATO: st (1080x1920), fe (1080x1350), qu (1200x1200) ou LARGURAxALTURA
# Variável opcional: CHROME (caminho do executável do Chrome/Chromium).
set -euo pipefail

if [[ $# -lt 2 || "$1" == "-h" || "$1" == "--help" ]]; then
  sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 0
fi
html="$1"; formato="$2"; saida="${3:-${html%.html}.png}"
case "$formato" in st) formato=1080x1920;; fe) formato=1080x1350;; qu) formato=1200x1200;; esac
[[ "$formato" =~ ^[0-9]+x[0-9]+$ ]] || { echo "erro: formato inválido: $formato" >&2; exit 1; }
[[ -f "$html" ]] || { echo "erro: arquivo não encontrado: $html" >&2; exit 1; }

chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[[ -x "$chrome" ]] || chrome="$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)"
[[ -n "$chrome" ]] || { echo "erro: Google Chrome não encontrado; defina a variável CHROME" >&2; exit 1; }

abs() { (cd "$(dirname "$1")" && printf '%s/%s' "$(pwd)" "$(basename "$1")"); }
"$chrome" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
  --force-device-scale-factor=1 --window-size="${formato/x/,}" --virtual-time-budget=4000 \
  --user-data-dir="${TMPDIR:-/tmp}/chrome-shot" --screenshot="$(abs "$saida")" "file://$(abs "$html")" >/dev/null 2>&1
[[ -s "$saida" ]] || { echo "erro: a renderização não gerou o arquivo $saida" >&2; exit 1; }
echo "$saida ($formato)"
