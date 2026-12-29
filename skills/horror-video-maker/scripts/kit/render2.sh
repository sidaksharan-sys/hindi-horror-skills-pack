#!/bin/bash
# render2.sh W OW OH CRF TAG shots...  one shot per CPU core, one thread each, longest first
export W=$1 OW=$2 OH=$3 CRF=$4 TAG=$5;shift 5;if [ -f LONG ];then export H=$((W*9/16));else export H=$((W*16/9));fi;export OMP_NUM_THREADS=1 OMP_WAIT_POLICY=passive
one(){ i=$1;ii=$(printf %02d $i);[ -f out/$TAG$ii.mp4 ]&&exit 0
python3 anim.py shot $i $W >/dev/null||exit 255
rm -f out/p$TAG$ii;mkfifo out/p$TAG$ii
ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s ${W}x$H -r 24 -i out/p$TAG$ii -vf scale=$OW:$OH:flags=area,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -crf $CRF out/tmp_$TAG$ii.mp4 2>/dev/null &
./r mesh out/sc${ii}_$W.txt $W $H out/p$TAG$ii||exit 255
wait;mv out/tmp_$TAG$ii.mp4 out/$TAG$ii.mp4;rm out/p$TAG$ii out/sc${ii}_$W.txt;echo done $i $(date +%T); }
export -f one
python3 -c "
import sys;sys.argv=['x'];sys.path.insert(0,'.')
import anim
s=[int(x) for x in '$*'.split()];print('\n'.join(map(str,sorted(s,key=lambda i:-(anim.SH[i][1]-anim.SH[i][0])))))" | xargs -P${JOBS:-$(nproc)} -I{} bash -c 'one {}'
