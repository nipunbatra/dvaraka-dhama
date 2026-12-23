"""Assemble the film. uv run --with numpy,scipy python tools/film_mix.py audio|picture|mux [en|hi]"""
import json,sys,subprocess,numpy as np; from scipy.io import wavfile
D='build_logs/film'; P=json.load(open(D+'/plan_en.json')); SR=48000; END=8.0; T=P['total']+END; S={s['id']:s for s in P['shots']}; N=int(T*SR)
def sh(*a): subprocess.run(['ffmpeg','-y','-v','error',*map(str,a)],check=True)
def wav(f):
    r,x=wavfile.read(f); assert r==SR,(f,r); x=x.astype(np.float32)/(32768. if x.dtype==np.int16 else 2147483648. if x.dtype==np.int32 else 1.); return np.repeat(x[:,None],2,1) if x.ndim==1 else x[:,:2]
def env(t0,t1,fi,fo): t=np.arange(N)/SR; return np.clip((t-t0)/max(fi,.01),0,1)*np.clip((t1-t)/max(fo,.01),0,1)
def bed(x,t0,t1,g,fi=2.5,fo=2.5,xf=4.0): # loop with overlaps, then fade in and out
    o=np.zeros((N,2),np.float32); L=len(x); q=int(xf*SR); w=np.ones(L,np.float32); w[:q]=np.sin(np.linspace(0,np.pi/2,q)); w[-q:]=np.cos(np.linspace(0,np.pi/2,q)); i=max(0,int(t0*SR)); e=min(N,int(t1*SR)); first=True
    while i<e: y=x*w[:,None]; n=min(L,N-i); o[i:i+n]+=y[:n]; i+=L-q
    return o*env(t0,t1,fi,fo)[:,None]*g
def hit(x,t,g): o=np.zeros((N,2),np.float32); i=int(t*SR); n=min(len(x),N-i); o[i:i+n]=x[:n]*g; return o
def audio(l):
    E=lambda n:wav(f'build_logs/a/env/{n}.wav'); M=lambda n:wav(f'build_logs/a/m48_{n}.wav'); t=lambda k:S[k]['t']; e=lambda k:S[k]['t']+S[k]['d']
    m=bed(M('grand'),2.5,e('gate')+2,1.0,4,3)+bed(M('yaman2'),t('avenue')-1,e('market')+2,.95,3,3)+bed(M('bhairav'),t('lake')-1,e('peacocks')+2,1.0,3,3)+bed(M('yaman2'),t('parijata')-1,e('sudharma')+2,.95,3,3)+bed(M('yaman'),t('evening')-1,t('sea2')+1.5,1.0,3,3.5)+bed(M('marwa'),t('sea2')+1,e('sea2')+1.5,1.0,3,3)+bed(M('grand'),t('always')-.5,T,.95,4,5)
    a=bed(E('sea'),0,e('gate')-3,.55,1.5,6)+bed(E('wind'),t('founding'),e('founding')+2,.4)+bed(E('birds'),t('gate')+6,e('avenue')+1,.22)+bed(E('anklets'),t('avenue'),e('market')+1,.5)+bed(E('birds'),t('lake'),e('lake')+1,.6,1.5,2)+bed(E('water'),t('lake'),e('lake')+1,.35)+bed(E('birds'),t('peacocks')-.5,e('parijata')+1,.45,1,2)+bed(E('bees'),t('parijata'),e('parijata')+.5,.35,1,1)+bed(E('birds'),t('sudharma'),e('sudharma'),.16)+bed(E('night'),t('evening')+3,e('evening')+1.5,.6,2,2)+bed(E('sea'),t('sea2')+2,T,.75,6,5)+bed(E('wind'),t('sea2'),e('sea2')+1,.35)
    a+=hit(E('conch'),t('gate')-1.1,.5)+hit(E('bell'),t('market')+3.4,.22)+hit(E('bell'),t('sudharma')+.3,.2)+hit(E('bell'),t('evening')+.6,.3)+hit(E('bell'),t('evening')+4.2,.24)+hit(E('conch'),t('always')+.2,.22)
    v=np.zeros((N,2),np.float32)
    for s in P['shots']: x=wav(f"{D}/v_{l}_{s['id']}.wav"); i=int(s['voice']*SR); v[i:i+len(x)]+=x
    k=int(.25*SR); r=np.sqrt(np.convolve((v[:,0]**2),np.ones(k)/k,'same')); d=1-.52*np.clip(r/.035,0,1); d=np.convolve(d,np.ones(k*2)/(k*2),'same')[:,None] # music leans back while the voice speaks
    x=v*1.0+m*.62*d+a*.75*(.45+.55*d); x*=np.clip((T-np.arange(N)/SR)/3.5,0,1)[:,None]; pk=np.abs(x).max(); wavfile.write(f'{D}/mix_{l}.wav',SR,(x/max(1,pk/.95)*32767).astype(np.int16)); sh('-i',f'{D}/mix_{l}.wav','-af','loudnorm=I=-15:TP=-1.2:LRA=11','-ar',SR,'-c:a','aac','-b:a','320k',f'{D}/mix_{l}.m4a'); print('audio',l,round(T,1),'s')
def srt(l):
    f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000); o=[]; n=1
    for s in P['shots']:
        d=len(wav(f"{D}/v_{l}_{s['id']}.wav"))/SR; w=s[l].split(); k=max(1,round(len(s[l])/84)); q=[w[i*len(w)//k:(i+1)*len(w)//k] for i in range(k)]; c=[len(' '.join(x)) for x in q]; t=s['voice']
        for x,y in zip(q,c): e=t+d*y/sum(c); o.append(f"{n}\n{f(t)} --> {f(e)}\n{' '.join(x)}\n"); n+=1; t=e
    open(f'film/dvarakadhama_{l}.srt','w').write('\n'.join(o))
def picture():
    C=[c for s in P['shots'] for c in s['cuts']]; a=[]; fc=[]; X=18/30
    for c in C: a+=['-i',f"{D}/c_en_{c['key']}.mp4"]
    n=len(C); fc.append(f"[0:v]settb=1/30,fps=30[x0]"); 
    for i in range(1,n): fc.append(f"[{i}:v]settb=1/30,fps=30[y{i}];[x{i-1}][y{i}]xfade=transition=fade:duration={X}:offset={C[i]['t']:.4f}[x{i}]")
    fc.append(f"[x{n-1}]tpad=stop_mode=clone:stop_duration={END},trim=0:{T:.3f},fade=t=in:st=0:d=1.8[v0]"); k=n; last='v0'; cards=[('title',1.6,S['sea']['voice']-.15,1.2,.9)]+[('ref_'+s['id'],s['t']+.8,min(s['t']+6.4,s['t']+s['d']-.4),.7,.7) for s in P['shots'] if s['ref'] and s['id']!='always']+[('ref_always',S['always']['t']+.8,S['always']['voice']+4.5,.7,.7),('verse',S['always']['voice']+S['always']['v']+.5,P['total']+.4,1.2,1.0)]
    for name,t0,t1,fi,fo in cards: a+=['-loop',1,'-framerate',30,'-t',f'{t1-t0:.3f}','-i',f'{D}/t_{name}.png']; fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d={fi}:alpha=1,fade=t=out:st={t1-t0-fo:.3f}:d={fo}:alpha=1,setpts=PTS+{t0:.3f}/TB[c{k}];[{last}][c{k}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]"); last=f'v{k}'; k+=1
    ps=[]
    for l in('en','hi'):
        t0=P['total']+.2; ps.append(subprocess.Popen([*map(str,['ffmpeg','-y','-v','error',*a,'-loop',1,'-framerate',30,'-t',f'{T-t0:.3f}','-i',f'{D}/t_end_{l}.png','-filter_complex',';'.join(fc)+f";[{k}:v]format=rgba,fade=t=in:st=0:d=1.1:alpha=1,setpts=PTS+{t0:.3f}/TB[e];[{last}][e]overlay=eof_action=pass,fade=t=out:st={T-1.4:.3f}:d=1.4,format=yuv420p[o]",'-map','[o]','-r',30,'-c:v','libx264','-preset','medium','-crf',21,'-maxrate','32M','-bufsize','64M','-movflags','+faststart',f'{D}/pic_{l}.mp4'])]))
    assert all(p.wait()==0 for p in ps); print('picture done')
c=sys.argv[1]; ls=sys.argv[2:] or ['en','hi']
if c=='prep':
    for n in('grand','yaman2','bhairav','marwa','yaman'): sh('-i',f'build_logs/a/m_{n}.wav','-af','loudnorm=I=-20:TP=-2:LRA=9','-ar',SR,'-ac',2,f'build_logs/a/m48_{n}.wav')
if c=='audio': [ (audio(l),srt(l)) for l in ls ]
if c=='picture': picture()
if c=='mux':
    for l in ls: sh('-i',f'{D}/pic_{l}.mp4','-i',f'{D}/mix_{l}.m4a','-c','copy','-movflags','+faststart','-metadata',f'title=Dvārakādhāma','-metadata:s:a:0',f"language={'eng' if l=='en' else 'hin'}",f'film/dvarakadhama_{l}.mp4'); print(l,'muxed')
