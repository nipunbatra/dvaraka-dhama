"""Every environmental sound in the app, synthesised from noise and sine waves. No recordings are used.
uv run --with numpy,scipy python tools/audio/synth.py [name...]  -> public/audio/env/*.m4a (and 48 kHz wavs in build_logs/a/env for the film mix)"""
import numpy as np,sys,subprocess,os; from scipy.signal import butter,sosfilt,fftconvolve; from scipy.io import wavfile
SR=48000; os.makedirs('build_logs/a/env',exist_ok=True); os.makedirs('public/audio/env',exist_ok=True)
def bp(x,lo,hi,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
T=lambda d:np.arange(int(d*SR))/SR
def pan(m,p): return np.stack([m*np.cos((p+1)*np.pi/4),m*np.sin((p+1)*np.pi/4)],1)
def reverb(x,rt=2.2,wet=.3,seed=1,lp=5200):
    r=np.random.default_rng(seed); n=int(rt*SR); ir=r.standard_normal((n,2))*np.exp(-6.9*np.arange(n)/n)[:,None]; ir=bp(ir,180,lp); ir/=np.sqrt((ir**2).sum(0)); y=np.stack([fftconvolve(x[:,c],ir[:,c]) for c in(0,1)],1); y[:len(x)]*=wet; y[len(x):]*=wet; y[:len(x)]+=x; return y
def loop(x,f=2.0): # equal-power self crossfade so the file loops
    n=int(f*SR); w=np.linspace(0,1,n)[:,None]; y=x[:-n].copy(); y[:n]=x[:n]*np.sqrt(w)+x[-n:]*np.sqrt(1-w); return y
def sea():
    r=np.random.default_rng(3); D=34; t=T(D); out=np.zeros((len(t),2)); base=bp(r.standard_normal((len(t),2)),40,420)*.35; out+=base*(1+.25*np.sin(2*np.pi*t/11))[:,None]
    for k in range(9):
        t0=k*3.7+r.uniform(-.6,.6); rise=r.uniform(1.4,2.2); fall=r.uniform(2.6,4.2); u=t-t0; e=np.where(u<0,np.exp(-(u/rise)**2*2.2),np.exp(-np.maximum(u,0)/fall*2.4)); n=r.standard_normal((len(t),2)); lo=bp(n,60,700); hi=bp(n,900,5200); e2=np.where(u<.15,0,np.exp(-np.maximum(u-.15,0)/fall*1.7))*np.clip((u-.15)/.5,0,1); a=r.uniform(.6,1); p=r.uniform(-.5,.5); g=np.array([1-p*.6,1+p*.6]); out+=(lo*e[:,None]*.9+hi*e2[:,None]*.22)*a*g
    return loop(out,3)
def wind():
    r=np.random.default_rng(5); D=26; t=T(D); n=r.standard_normal((len(t),2)); m=.55+.3*np.sin(2*np.pi*t/9.3+1)+.2*np.sin(2*np.pi*t/4.1); a=bp(n,90,480)*m[:,None]; leaf=bp(r.standard_normal((len(t),2)),2200,7800)*(np.clip(m-.45,0,1)**1.5)[:,None]*.20; return loop(a+leaf,3)
def chirp(f0,f1,d,h=.15,vib=0,vr=30): t=T(d); f=f0+(f1-f0)*(t/d)+vib*np.sin(2*np.pi*vr*t); ph=2*np.pi*np.cumsum(f)/SR; e=np.sin(np.pi*np.clip(t/d,0,1))**.7; return (np.sin(ph)+h*np.sin(2*ph))*e
def put(o,m,at,g,p): i=int(at*SR); m=m[:max(0,len(o)-i)]; o[i:i+len(m)]+=pan(m,p)*g
def birds():
    r=np.random.default_rng(11); D=44; o=np.zeros((int(D*SR),2))
    for b in range(7): # sparrows and warblers, each with its own phrase
        f=r.uniform(2600,5200); p=r.uniform(-.9,.9); g=r.uniform(.05,.16); phrase=[(r.uniform(.8,1.3),r.uniform(.8,1.3),r.uniform(.04,.13),r.uniform(.03,.12)) for _ in range(r.integers(2,7))]; t=r.uniform(0,5)
        while t<D-2:
            u=t
            for a,c,d,gap in phrase: put(o,chirp(f*a,f*c,d,.1,f*.02,45),u,g*r.uniform(.7,1),p); u+=d+gap
            t=u+r.uniform(1.6,6.5)
    for t0,p in [(6,-.6),(21,-.6),(35,-.55)]: # koel: rising two-note whistle, repeated a little higher each time
        for k in range(5): f=720*(1.035**k); put(o,np.concatenate([chirp(f,f*1.04,.16,.12),np.zeros(int(.03*SR)),chirp(f*1.12,f*1.62,.36,.10)]),t0+k*.95,.10+.015*k,p)
    for t0,p in [(14.5,.7),(29.5,.75)]: # a distant peacock
        for k in range(3):
            t=T(.62); f=620+430*np.sin(np.pi*np.clip(t/.62,0,1))**.8; ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(ph*h)/h**1.1 for h in range(1,7)); put(o,bp(s*np.sin(np.pi*t/.62)**.6,500,3600),t0+k*.8,.035,p)
    return loop(reverb(o,1.6,.35,4)[:len(o)],2)
def water():
    r=np.random.default_rng(6); D=16; t=T(D); o=bp(r.standard_normal((len(t),2)),500,3800)*.16*(1+.2*np.sin(2*np.pi*t/3.3))[:,None]
    for _ in range(620): f=r.uniform(420,1900); d=r.uniform(.02,.07); tt=T(d); s=np.sin(2*np.pi*(f*tt+f*r.uniform(1,5)*tt**2))*np.exp(-tt/d*4); put(o,s,r.uniform(0,D-.1),r.uniform(.03,.16),r.uniform(-1,1))
    return loop(o,1.5)
def night():
    r=np.random.default_rng(8); D=24; t=T(D); o=np.zeros((len(t),2))
    for k in range(6): f=r.uniform(3300,5200); rate=r.uniform(14,26); duty=r.uniform(.8,2.4); m=(np.sin(2*np.pi*rate*t+k)>.1)*1.; m=bp(m,None,160,1)*(np.sin(2*np.pi*t/duty+k)>-.35); m=bp(m,None,40,1); o+=pan(np.sin(2*np.pi*f*t)*m,r.uniform(-1,1))*r.uniform(.02,.055)
    o+=bp(r.standard_normal((len(t),2)),80,300)*.05; return loop(o,2)
def bell():
    t=T(7); o=np.zeros(len(t)); f=523.
    for q,a,d in [(.5,.55,6),(1,1,4.6),(1.19,.55,3.6),(1.5,.42,2.8),(2.0,.7,2.6),(2.52,.35,1.7),(3.01,.3,1.3),(4.1,.22,.8),(5.4,.14,.45),(6.8,.09,.25)]: o+=a*np.exp(-t*3.0/d)*(np.sin(2*np.pi*f*q*t)+.6*np.sin(2*np.pi*f*q*1.0022*t+1))
    o+=bp(np.random.default_rng(1).standard_normal(len(t)),1800,9000)*np.exp(-t*90)*.6; return reverb(pan(o*np.clip(t/.002,0,1),0),2.6,.28,2)
def conch():
    D=6.4; t=T(D); r=np.random.default_rng(2); f=207*(1-.10*np.exp(-t/.16))*(1+.004*np.sin(2*np.pi*4.6*t)*np.clip(t-1,0,1))*(1-.05*np.clip((t-5.4)/1.,0,1)**2); ph=2*np.pi*np.cumsum(f)/SR; env=np.clip(t/.35,0,1)**1.4*np.clip((D-t)/1.1,0,1)**1.3; br=1+.5*np.clip(t/1.5,0,1); o=sum(np.sin(ph*h+h*.7)*a*(br if h>2 else 1) for h,a in [(1,1),(2,.62),(3,.44),(4,.20),(5,.13),(6,.07),(7,.045),(8,.03)])
    o+=bp(r.standard_normal(len(t)),300,1500)*.10; return reverb(pan(o*env,0),3.4,.5,5,3600)
def anklets():
    r=np.random.default_rng(12); D=20; o=np.zeros((int(D*SR),2))
    for _ in range(5):
        p=r.uniform(-.8,.8); t=r.uniform(0,6); st=r.uniform(.5,.62)
        while t<D-1:
            for k in range(r.integers(6,14)):
                for q in range(4): f=r.uniform(5200,9200); d=.10; tt=T(d); put(o,np.sin(2*np.pi*f*tt)*np.exp(-tt*46),t+q*.012,.03,p)
                t+=st*r.uniform(.96,1.04)
                if t>D-1: break
            t+=r.uniform(3,7)
    for t0 in np.arange(1,18,4.4): # a faraway mridangam
        for k,(b,g) in enumerate([(0,.2),(.36,.10),(.54,.10),(.72,.18),(1.08,.09),(1.44,.16)]): tt=T(.4); f=92 if k in(0,3) else 210; put(o,np.sin(2*np.pi*(f*tt+18*(1-np.exp(-tt*22))))*np.exp(-tt*(9 if f<100 else 16)),t0+b,g,.4)
    return loop(reverb(o,1.4,.5,9)[:len(o)],1.5)
def bees():
    r=np.random.default_rng(14); D=12; t=T(D); o=np.zeros((len(t),2))
    for k in range(7): f=r.uniform(168,246)*(1+.03*np.sin(2*np.pi*t*r.uniform(.3,.9)+k)+.012*np.sin(2*np.pi*t*r.uniform(3,7))); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(ph*h)/h for h in range(1,9)); a=np.clip(np.sin(2*np.pi*t*r.uniform(.08,.24)+k*1.9),0,1)**1.4; o+=pan(s*a,np.sin(k*2.1))*.12
    return loop(bp(o,150,2600),1.5)
A=dict(sea=(sea,.30),wind=(wind,.26),birds=(birds,.5),water=(water,.34),night=(night,.25),bell=(bell,.7),conch=(conch,.6),anklets=(anklets,.4),bees=(bees,.35))
if __name__=='__main__':
    for n in (sys.argv[1:] or A):
        f,pk=A[n]; x=f(); x=x/np.abs(x).max()*pk; w=f'build_logs/a/env/{n}.wav'; wavfile.write(w,SR,(x*32767).astype(np.int16)); subprocess.run(['ffmpeg','-y','-v','error','-i',w,'-c:a','aac','-b:a','96k',f'public/audio/env/{n}.m4a'],check=True); print(n,round(len(x)/SR,1),'s')
