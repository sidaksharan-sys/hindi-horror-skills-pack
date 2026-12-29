# join.sh <Output> <Part1.mp4> <Part2.mp4> ...  joins finished chapters of a long film (same size and fps) without re-rendering
K=$(cd "$(dirname "$0")" && pwd);cd $K/..;O=$1;shift;l=$(mktemp);for p in "$@";do case $p in /*)echo "file '$p'";;*)echo "file '$PWD/$p'";;esac;done>$l
ffmpeg -y -v error -f concat -safe 0 -i $l -c:v copy -af aresample=async=1 -c:a aac -b:a 192k -movflags +faststart $O.mp4&&ffprobe -v error -show_entries format=duration:stream=width,height -of compact $O.mp4&&echo READY $PWD/$O.mp4;rm -f $l
