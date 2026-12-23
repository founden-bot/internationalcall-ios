#!/bin/zsh
# compose-translate.sh <folder of a shots-<n> release made with ci/shots-translate.txt> <out folder>
# Puts captions-translate.txt over the real app screenshots: <out>/<locale>/<nn>-<name>.png, ready for submit.py's upload.
set -eu
here=${0:A:h}; in=$1; out=$2
typeset -A src=(en en es-MX es es-ES es pt-BR pt)
while IFS='|' read -r loc name head line; do
  l=${src[$loc]:-$loc}; f=$(ls $in/*-$l-$name.png | head -1); mkdir -p $out/$loc
  n=1; [ $name = abroad ] && n=2; [ $name = top ] && n=3
  node $here/compose-screenshot.mjs $f $out/$loc/$n-$name.png "$head" "$line" < /dev/null
done < $here/captions-translate.txt
