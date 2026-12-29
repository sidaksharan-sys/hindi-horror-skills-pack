import subprocess,sys
import os
SC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'scare.wav')  # your own scream/sting; a synthetic one is made if missing
def need_scare():
    if not os.path.exists(SC): run(['-filter_complex',"anoisesrc=d=1.5:c=white:r=48000,bandpass=f=1700:w=1500,volume='1.6*exp(-1.3*t)':eval=frame[n];sine=f=930:d=1.5:r=48000,vibrato=f=19:d=0.9,volume='0.7*exp(-1.1*t)':eval=frame[a];sine=f=1390:d=1.5:r=48000,vibrato=f=23:d=0.9,volume='0.5*exp(-1.2*t)':eval=frame[b];sine=f=55:d=1.5:r=48000,volume='1.4*exp(-3*t)':eval=frame[c];[n][a][b][c]amix=inputs=4:normalize=0,acrusher=bits=8:mode=log:mix=0.4,volume=0.3,aformat=channel_layouts=stereo[o]",'-map','[o]',SC])
FX=dict(room=",aecho=0.8:0.5:45|90:0.12|0.07",small=",aecho=0.8:0.6:23|37:0.22|0.15",out=",aecho=0.8:0.5:60|130:0.10|0.06",dry="",
 radio=",highpass=f=420,lowpass=f=3000,acrusher=bits=9:mode=log:mix=0.35,aecho=0.8:0.5:19:0.2",door=",lowpass=f=1500,aecho=0.8:0.6:40|90:0.25|0.15",hall=",aecho=0.8:0.6:120|260:0.28|0.18")
def run(c):
    r=subprocess.run(['ffmpeg','-y','-v','error']+c,capture_output=True,text=True)
    if r.returncode: print(r.stderr[:900]);sys.exit(1)
def mix(d,total,lines,music=(.30,.36,.42),mus_end=None,music2=None,sfx=(),scare=None,black=None,heart=None,booms=(),ghostp=.6):
    # lines: (clip,a,b,t,fx,lufs) ; fx 'ghost'/'ghostkid' = layered octave voice.  sfx: (file,ss,dur,t,dB,extra)
    os.chdir(d);inp=[];F=[];mx=[]
    def add(f): inp.extend(['-i',f]);return len(inp)//2-1
    for i,(n,a,b,t,fx,l) in enumerate(lines):
        o=f'L{i}.wav'
        if fx.startswith('ghost'):
            p=.5 if 'kid' in fx else ghostp;run(['-ss',str(a),'-to',str(b),'-i',n+'.mp3','-filter_complex',f"[0]aresample=48000,asplit=2[a][b];[b]rubberband=pitch={p},volume=0.6[c];[a][c]amix=inputs=2:normalize=0,aecho=0.8:0.5:80|190:0.2|0.12,loudnorm=I={l}:TP=-2,aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=0.5",o])
        else: run(['-ss',str(a),'-to',str(b),'-i',n+'.mp3','-af',f"highpass=f=75{FX[fx]},loudnorm=I={l}:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,apad=pad_dur=0.5",o])
        k=add(o);F.append(f"[{k}]adelay={int(t*1000)}:all=1[v{i}]");mx.append(f'[v{i}]')
    me=mus_end or total;g=music;hm=os.path.exists('music.mp3')
    if not hm: run(['-f','lavfi','-i',f"sine=f=41:d={total}:r=48000,volume=0.5,tremolo=f=0.3:d=0.6",'-f','lavfi','-i',f"anoisesrc=d={total}:c=brown:r=48000:a=0.4",'-filter_complex','amix=inputs=2,lowpass=f=300','music.mp3'])
    k=add('music.mp3')
    F.append(f"[{k}]aresample=48000,atrim=0:{me},volume='if(lt(t,{me*.45}),{g[0]},if(lt(t,{me*.78}),{g[1]},{g[2]}))':eval=frame,afade=t=in:d=0.4,afade=t=out:st={me-.6}:d=0.5[mu]");mx.append('[mu]')
    if music2:
        ss,t,p,v=music2;k=add('music.mp3');F.append(f"[{k}]aresample=48000,atrim={ss}:{ss+total-t+1},asetpts=PTS-STARTPTS,rubberband=pitch={p},volume={v},afade=t=in:d=1,afade=t=out:st={total-t-.9}:d=0.8,adelay={int(t*1000)}:all=1[mu2]");mx.append('[mu2]')
    for i,(f,ss,du,t,db,ex) in enumerate(sfx):
        k=add(f if '/' in f else f+'.mp3');F.append(f"[{k}]aresample=48000,aformat=channel_layouts=stereo,atrim={ss}:{ss+du},asetpts=PTS-STARTPTS,volume={db}dB{','+ex if ex else ''},afade=t=in:d=0.04,afade=t=out:st={max(0,du-.35)}:d=0.35,adelay={int(t*1000)}:all=1[x{i}]");mx.append(f'[x{i}]')
    if scare is not None:
        need_scare()
        k=add(SC);F.append(f"[{k}]aresample=48000,asplit[s1][s2];[s2]rubberband=pitch=0.6[s2l];[s1][s2l]amix=inputs=2:normalize=0,volume=3.4,alimiter=limit=0.96,atrim=0:1.5,adelay={int((scare-.04)*1000)}:all=1[sc]");mx.append('[sc]')
    if heart:
        t,du,pr=heart;F.append(f"sine=f=46:d={du}:r=48000,volume='0.5*(lt(mod(t,{pr}),0.13)+0.7*between(mod(t,{pr}),0.25,0.38))':eval=frame,lowpass=f=110,adelay={int(t*1000)}:all=1[hb]");mx.append('[hb]')
    for i,t in enumerate(booms): F.append(f"sine=f=34:d=2.2:r=48000,volume='0.8*exp(-2.1*t)':eval=frame,adelay={int(t*1000)}:all=1[bm{i}]");mx.append(f'[bm{i}]')
    bl=f",volume='if(between(t,{black[0]},{black[1]}),0.02,1)':eval=frame" if black else ''
    F.append(''.join(mx)+f"amix=inputs={len(mx)}:normalize=0:duration=longest,apad,atrim=0:{total},volume=2dB,alimiter=limit=0.86:level=false:attack=3:release=70{bl},aresample=48000[o]")
    run(inp+['-filter_complex',';'.join(F),'-map','[o]','-ar','48000','mix.wav'])
    r=subprocess.run("ffmpeg -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -16",shell=True,capture_output=True,text=True).stdout
    import re;ms=re.findall(r'I:\s+(-?[\d.]+)\s+LUFS',r);I=float(ms[-1]) if ms else -15.0;print('LUFS:',I)
    if abs(I+15)>.7: run(['-i','mix.wav','-af',f'volume={-15-I}dB,alimiter=limit=0.86:level=false:attack=3:release=70','-ar','48000','m2.wav']);os.replace('m2.wav','mix.wav');print('gain adj',-15-I)
