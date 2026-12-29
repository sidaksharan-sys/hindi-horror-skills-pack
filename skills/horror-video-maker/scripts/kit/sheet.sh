# sheet.sh width cols t1 t2 ...  -> A.png in cwd
w=$1;c=$2;shift 2;n=0;rm -f h_*.png;a=("$@")
export OMP_NUM_THREADS=2
while [ $n -lt ${#a[@]} ];do l=$(IFS=,;echo "${a[*]:$n:$c}");python3 anim.py sheet h_$(printf %02d $n).png $l $w||exit 1;n=$((n+c));done
python3 -c "
import glob
from PIL import Image
ims=[Image.open(f) for f in sorted(glob.glob('h_*.png'))];W=max(i.size[0] for i in ims);H=ims[0].size[1]
S=Image.new('RGB',(W,H*len(ims)));[S.paste(m,(0,i*H)) for i,m in enumerate(ims)];S.save('A.png')"
