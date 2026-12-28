#!/bin/bash
# Bilder zu Video mit Hammerklang: film.sh <Bildordner> <Ausgabe.mp4>. Schläge bei (11+23k)/24 s wie in szene.py.
L="$(cd "$(dirname "$0")/../zeitreise/laute" && pwd)"; A=("$L"/amboss*.mp3); IN=(); F=""; X=""
for k in 0 1 2 3 4 5; do ms=$(( (11+23*k)*1000/24 )); IN+=(-i "${A[$((k%3))]}"); F+="[$((k+1))]adelay=$ms:all=1[a$k];"; X+="[a$k]"; done
ffmpeg -nostdin -v error -y -framerate 24 -start_number 60 -i "$1/%04d.jpg" "${IN[@]}" -filter_complex "$F${X}amix=inputs=6:normalize=0,alimiter=limit=0.9[a]" -map 0:v -map "[a]" -t 6 -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "$2"
