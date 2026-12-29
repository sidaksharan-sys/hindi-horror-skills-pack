import sys
for l in sys.stdin:
    t=[x.strip() for x in l.split(',') if x.strip()]
    if t: print(len(t),'tags, youtube chars',sum(len(x)+(2 if ' ' in x else 0) for x in t)+len(t)-1,'dups',len(t)-len(set(t)))
