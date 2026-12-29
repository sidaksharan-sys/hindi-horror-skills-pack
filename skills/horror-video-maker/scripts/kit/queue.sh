#!/bin/bash
# queue.sh <film folder> <last shot number> <output name> [width]
# Renders all shots (already finished ones are skipped, so it can be relaunched after a time limit), joins them,
# runs <film>/captions.py and writes a contact sheet <film>/check.png + loudness.
export OMP_WAIT_POLICY=passive
K=$(cd "$(dirname "$0")" && pwd);R=$K/..;D=$1;L=$2;O=$3;cd $R/$D||exit 1
if [ -f LONG ];then W=${4:-1280};OW=1920;OH=1080;TW=320;else W=${4:-1080};OW=1080;OH=1920;TW=190;fi
[ -f out/width ]&&[ "$(cat out/width)" != "$W" ]&&{ echo "shots were rendered at width $(cat out/width); delete out/fn*.mp4 first or pass the same width";exit 1; };echo $W>out/width
$K/render2.sh $W $OW $OH 16 fn $(seq 0 $L) >>out/fn.log 2>&1||{ echo RENDER FAILED;tail -3 out/fn.log;exit 1; }
for i in $(seq 0 $L);do echo "file '$PWD/out/fn$(printf %02d $i).mp4'";done>out/fn.txt
ffmpeg -y -v error -f concat -safe 0 -i out/fn.txt -c copy out/fn_all.mp4&&python3 captions.py out/fn_all.mp4 $R/$O.mp4||exit 1
ffmpeg -y -v error -i $R/$O.mp4 -vf "fps=1/1.5,scale=$TW:-2,tile=8x8" -frames:v 1 check.png
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $R/$O.mp4
ffmpeg -i $R/$O.mp4 -af ebur128=peak=true -f null - 2>&1|tail -12|grep -E "I:|Peak:";echo READY $R/$O.mp4
