"""Construct concrete earnings histories where the statute's exact AIME differs from the AIME obtained
by rounding indexed earnings to the cent (CFR 404.211(d)(3)) and/or by the POMS 7-decimal-factor procedure."""
import sys, os, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from statute import *
rng=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 3)
by,bm,bd=1964,6,15                    # attains 62 in 2026; 35 computation years
E,start,elapsed,n=computation_years(by,bm,bd)
found=[]
for trial in range(20000):
    level=rng.uniform(0.5,1.6)
    yrs=list(range(start,E))
    zero=set(rng.sample(yrs[:20],5))
    earn={}
    for y in yrs:
        earn[y]=0 if y in zero else min(BASE[y], int(level*float(AWI.get(y,AWI[2024]))*rng.uniform(0.85,1.15)))
    # face-value year (E-2 .. E-1): tune 2025 to put the exact total just below a multiple of 12n
    for mode in ('cfr','poms'):
        S=sum(index_earnings({y:v for y,v in earn.items() if y!=2025},E,'statute').values(),F(0))
        S2=sum(index_earnings({y:v for y,v in earn.items() if y!=2025},E,mode).values(),F(0))
        d=S2-S
        if d==0: continue
        frac=S-int(S)
        # need integer x with S+x in [12n*k - |d|, 12n*k) when d>0, or S+x in [12n*k, 12n*k+|d|) when d<0
        if d>0 and frac>1-d:
            target=(int(S)//(12*n)+3)*(12*n)          # a multiple of 12n above S
            x=target-int(S)-1                       # S+x = target-1+frac in [target-d, target)
        elif d<0 and frac< -d:
            target=(int(S)//(12*n)+3)*(12*n)
            x=target-int(S)                         # S+x = target+frac in [target, target+|d|)
        else: continue
        if not (0<=x<=BASE[2025]): continue
        e2=dict(earn); e2[2025]=x
        a_s=aime(e2,by,bm,bd,'statute')[0]; a_m=aime(e2,by,bm,bd,mode)[0]
        if a_s!=a_m:
            found.append({'mode':mode,'earn':e2,'aime_statute':a_s,'aime_'+mode:a_m,
              'pia_statute':str(pia_from_aime(a_s,E)),'pia_'+mode:str(pia_from_aime(a_m,E)),
              'total_statute':str(aime(e2,by,bm,bd,'statute')[1]),'total_'+mode:str(aime(e2,by,bm,bd,mode)[1])})
    if len([f for f in found if f['mode']=='cfr'])>=2 and len([f for f in found if f['mode']=='poms'])>=2: break
json.dump(found,open(os.path.join(ROOT,'out','flip_examples.json'),'w'),indent=1)
for f in found: print(f['mode'],'AIME statute',f['aime_statute'],'vs',f['aime_'+f['mode']],'PIA',f['pia_statute'],'vs',f['pia_'+f['mode']],'| dS',float(F(f['total_'+f['mode']])-F(f['total_statute'])))
print('trials',trial+1)
