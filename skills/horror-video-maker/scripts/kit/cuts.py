# cuts.py <status.json> [gap seconds]  : splits one speaker's take into lines using ElevenLabs' free word times.
# status.json = the saved answer of creative_get_flow_run_status (media[].words). Prints (start, end, words) for setlines() and mix().
import sys,json
d=json.load(open(sys.argv[1]));gap=float(sys.argv[2]) if len(sys.argv)>2 else .9
for m in d.get('media',[]):
    print('#',(m.get('voice') or {}).get('name','voice'),round(m.get('duration_secs') or 0,2),'s');L=[];tag=False
    for w in m.get('words') or []:
        t=w['text'].strip()
        if w.get('type')=='spacing' or not t: continue
        if t.startswith('['): tag=True
        if tag: tag=not t.endswith(']');continue
        if L and w['start']-L[-1][1]<gap: L[-1][1]=w['end'];L[-1][2].append(t)
        else: L.append([w['start'],w['end'],[t]])
    for a,b,t in L: print(f'({max(0,a-.05):.2f}, {b+.12:.2f})',' '.join(t))
