#!/bin/bash
# run_demo.sh <studio dir> [width]  - proves the whole pipeline works, without any voice service (placeholder beeps instead of voices)
set -e; H=$(cd "$(dirname "$0")"&&pwd);cd "$1";bash kit/new.sh demo;cd demo;cp $H/*.py .
sp(){ ffmpeg -y -v error -f lavfi -i "sine=f=$2:d=$3:r=48000" -af "volume='0.8*pow(abs(sin(t*$4)),2)':eval=frame" aud/$1.mp3; }
sp ladka 210 1.7 9;sp chacha 120 5.1 7
python3 audio.py;bash ../kit/sheet.sh 270 7 .8 3 5.2 5.7 6.6 9 12;cd ..;bash kit/queue.sh demo 4 Demo ${2:-360}
