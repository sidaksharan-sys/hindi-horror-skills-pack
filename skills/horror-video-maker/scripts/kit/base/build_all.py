"""Builds every mesh into ./mesh (run inside kit/base; needs numpy, scipy, scikit-image, Pillow). ~3-6 minutes on 2 cores."""
import os,subprocess,sys,glob
os.makedirs('mesh',exist_ok=True)
for m in('model.py','model2.py','model3.py'):
    r=subprocess.run([sys.executable,m],stdout=subprocess.DEVNULL)
    if r.returncode: sys.exit(f'{m} failed')
from model9 import *
def fontpath(*names):
    dirs=('/data/user/0/ai.antigem/files/home/projects/.agents/skills/lokkatha-horror/assets','/data/user/0/ai.antigem/files/home/projects/horror_story_studio/sookhe_kuen_2d/fonts','/data/user/0/ai.antigem/files/usr/share/fonts','/usr/share/fonts','/Library/Fonts','/System/Library/Fonts',os.path.expanduser('~/.fonts'),'C:/Windows/Fonts')
    fs=[f for d in dirs if os.path.isdir(d) for e in('ttf','otf') for f in glob.glob(f'{d}/**/*.{e}',recursive=True)]
    for n in names:
        for f in fs:
            if n.lower() in os.path.basename(f).lower(): return f
    return fs[0]
if __name__=='__main__':
    B=fontpath('Poppins-Bold','Montserrat','DejaVuSans-Bold','Arial')
    quad('quad');cube();cube('slab',30);pigtails();bow();hair_girl();sehra();mala();petals();cyl('cyl',1.,1.);boxm('door',1.0,2.1,.07,.02,.42,.03);lap();seat();headstone();mound('mound');mound('mound_o',True);bell()
    for i in range(0,10): text(f't_{i}',str(i),B,90)
    for a in sys.argv[1:]: text('t_'+a.lower().replace(' ','_'),a,B)
    for i in range(22): sheet_pose(f'sh{i:02d}',i/21)
    print(len(os.listdir('mesh')),'meshes ready')
