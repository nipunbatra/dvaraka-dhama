"""Original procedural texture set. Run: uv run --with numpy,scipy,pillow python tools/textures/make.py [name ...]"""
import sys,math,json,numpy as np
sys.path.insert(0,'tools/textures')
from relief import *
from multiprocessing import Pool
PI=math.pi
# ------------------------------------------------------------------ trim sheet
STRIPS=[('lotus',128),('beads',64),('scroll',192),('gaja',256),('hamsa',192),('ratna',128),('swag',192),('gavaksha',256),('niche',384),('flute',128),('mango',128)]
def ground(R,b=6):  # raised border rails top & bottom
    R.add(lambda p:(p.rect(-9,0,R.W+9,b),p.rect(-9,R.H-b,R.W+9,R.H)),b/2,.5)
def s_lotus(R):
    n=16;w=R.W/n
    for k in range(n):
        x=(k+.5)*w
        R.add(lambda p:p.poly(petal(x+w/2,R.H*1.02,-PI/2,R.H*.80,w*.85)),16,.45)
    for k in range(n):
        x=(k+.5)*w
        R.add(lambda p:p.poly(petal(x,R.H*1.02,-PI/2,R.H*.98,w*1.05)),24,.85,mode='over',tag=1)
        R.add(lambda p:p.poly(petal(x,R.H*1.02,-PI/2,R.H*.72,w*.62)),10,.25,mode='add')
        R.add(lambda p:p.line([(x,R.H),(x,R.H*.36)],[5,2]),3,.2,mode='add')
def s_beads(R):
    n=32;w=R.W/n
    R.add(lambda p:(p.rect(-9,0,R.W+9,7),p.rect(-9,R.H-7,R.W+9,R.H)),4,.5)
    for k in range(n): R.add(lambda p:p.circ((k+.5)*w,R.H/2,w*.36),w*.36,1,tag=1)
def s_scroll(R):
    ground(R);n=8;w=R.W/n;c=R.H/2;A=R.H*.20
    pts=[(x,c+A*math.sin(2*PI*x/(2*w))) for x in np.linspace(-20,R.W+20,400)]
    R.add(lambda p:p.line(pts,13),6,.6)
    for k in range(n):
        x=(k+.5)*w;up=1 if k%2==0 else -1;cy=c-up*R.H*.10
        R.add(lambda p:p.line(spiral(x,cy,R.H*.31,R.H*.10,(PI/2 if up>0 else -PI/2),-1.1*up),np.linspace(12,7,40)),6,.65)
        for j in range(8): R.add(lambda p:p.poly(petal(x,cy,j*PI/4,R.H*.15,R.H*.10)),8,.75,tag=1)
        R.add(lambda p:p.circ(x,cy,9),9,1.0,tag=1)
        for j in range(7):
            a=PI/2*up+(-1.1*up*2*PI)*(j/7)*.85; r=R.H*(.31-.21*j/7*.85)
            px,py=x+r*math.cos(a),cy+r*math.sin(a)
            R.add(lambda p:p.poly(petal(px,py,a-.7*up,R.H*.17,R.H*.10)),9,.55)
        R.add(lambda p:p.poly(petal(x+w*.5,c,up*PI/2+.4,R.H*.34,R.H*.16)),12,.6)
        R.add(lambda p:p.poly(petal(x+w*.5,c,-up*PI/2-.4,R.H*.34,R.H*.16)),12,.6)
def s_gaja(R):
    ground(R,9);n=8;w=R.W/n;H=R.H
    for k in range(n):
        x=(k+.5)*w;y=H*.44
        def body(p):
            p.ell(x-8,y,72,50);p.ell(x+62,y-24,38,42)                      # body, head
            lift=[0,10,4,-6][k%4]
            for lx,o in((-58,0),(-30,lift),(22,0),(46,-lift*.6)):
                p.line([(x+lx,y+20),(x+lx+o,y+70),(x+lx+o,H-14)],[38,31,33])
            tr=[(x+90,y-14),(x+102,y+24),(x+100,y+62),(x+112,y+84),(x+122,y+74)] if k%2 else [(x+90,y-18),(x+112,y+8),(x+116,y-30),(x+106,y-58),(x+96,y-62)]
            p.line(tr,[34,26,18,13,10]);p.line([(x-76,y-14),(x-88,y+24),(x-86,y+50)],[8,6,9])
        R.add(body,34,.75,tag=1)
        R.add(lambda p:p.ell(x+36,y-20,25,34,.15),14,.25,mode='add')
        R.add(lambda p:p.poly([(x-56,y-52),(x+16,y-54),(x+18,y+26),(x-20,y+40),(x-58,y+26)]),6,.16,mode='add')
        for j in range(5): R.add(lambda p:p.circ(x-50+j*15,y+24-abs(j-2)*-3,5),5,.18,mode='add')
        for j in range(3): R.add(lambda p:p.poly(petal(x-20,y-10,j*2*PI/3-PI/2,18,14)),6,.15,mode='add')
        R.add(lambda p:p.line([(x+86,y+2),(x+108,y+12),(x+120,y+6)],[9,7,3]),4,.95)
        R.add(lambda p:p.poly([(x-40,y-50),(x+4,y-52),(x+2,y-84),(x-36,y-84)]),8,.6)
        R.add(lambda p:p.poly(petal(x-18,y-80,-PI/2,22,40)),8,.7)
        R.add(lambda p:p.circ(x+74,y-26,3.5),3,.3,mode='cut')
def s_hamsa(R):
    ground(R,7);n=12;w=R.W/n;H=R.H
    for k in range(n):
        x=(k+.44)*w;y=H*.60
        def body(p):
            p.ell(x,y,48,28,-.12)
            p.line(bez((x+34,y-6),(x+74,y-14),(x+36,y-58),(x+62,y-74)),np.linspace(26,13,24));p.circ(x+64,y-74,12)
            p.poly([(x+70,y-80),(x+92,y-68),(x+70,y-66)])
            p.line([(x-6,y+20),(x-8,H-14),(x+8,H-13)],6);p.line([(x+14,y+20),(x+18,H-14),(x+34,H-13)],6)
        R.add(body,20,.75,tag=1)
        for j in range(4):
            R.add(lambda p:p.line(spiral(x-62+j*6,y-22-j*13,20-j*2,5,PI*.55,.95),np.linspace(11,7,40)),6,.55)
        for j in range(4): R.add(lambda p:p.poly(petal(x+18-j*3,y-12+j*7,PI+.25-j*.1,56-j*8,15)),7,.22,mode='add')
def s_ratna(R):
    ground(R,6);n=16;w=R.W/n;c=R.H/2
    for k in range(n):
        x=(k+.5)*w
        if k%2==0:
            R.add(lambda p:p.poly([(x-w*.44,c),(x,c-46),(x+w*.44,c),(x,c+46)]),10,.5)
            R.add(lambda p:p.poly([(x-w*.26,c),(x,c-27),(x+w*.26,c),(x,c+27)]),20,.55,base=.4,tag=2,shape=lambda d:np.clip(d,0,1))
        else:
            for j in range(8): R.add(lambda p:p.poly(petal(x,c,j*PI/4,46,24)),12,.7,tag=1)
            R.add(lambda p:p.circ(x,c,14),12,1,tag=2)
def s_swag(R):
    ground(R,7);n=8;w=R.W/n;H=R.H
    for k in range(n):
        x0=k*w;pts=[(x0+w*t,18+H*.52*(1-(2*t-1)**2)) for t in np.linspace(0,1,40)]
        for i in range(0,40,2): R.add(lambda p:p.circ(*pts[i],12),11,.8,tag=1)
        pts2=[(x0+w*t,14+H*.26*(1-(2*t-1)**2)) for t in np.linspace(0,1,40)]
        R.add(lambda p:p.line(pts2,8),4,.5)
        def pend(p):
            p.line([(x0,10),(x0,H*.55)],10);p.poly(petal(x0,H*.93,-PI/2,H*.42,34));p.circ(x0,24,18)
        R.add(pend,12,.85,tag=1)
        for j in range(7): R.add(lambda p:p.poly(petal(x0+w/2,H*.73,PI*j/6,26,17)),8,.6)
        R.add(lambda p:p.circ(x0+w/2,H*.73,10),9,.9,tag=2)
def s_gavaksha(R):
    ground(R,8);n=8;w=R.W/n;H=R.H
    def horseshoe(cx,cy,r): 
        a=np.linspace(PI*.78,PI*2.22,50);return [(cx+r*math.cos(t),cy+r*math.sin(t)) for t in a]
    for k in range(n):
        x=(k+.5)*w;cy=H*.52
        for r,wd,h in((92,16,.6),(68,12,.8),(46,9,.95)): R.add(lambda p:p.line(horseshoe(x,cy,r),wd),wd/2,h,tag=1 if r==68 else 0)
        for j in range(12): R.add(lambda p:p.poly(petal(x,cy,j*PI/6,34,17)),7,.75,tag=1)
        R.add(lambda p:p.circ(x,cy,11),10,1,tag=2)
        R.add(lambda p:p.poly(petal(x,cy-92,-PI/2,30,34)),10,.7)
        for s in(-1,1): R.add(lambda p:p.line(spiral(x+s*88,H*.80,26,6,PI/2,-s*1.1),np.linspace(12,7,40)),6,.6)
        R.add(lambda p:p.line([(x-w/2,H-24),(x+w/2,H-24)],14),6,.5)
        xb=k*w;R.add(lambda p:p.poly(petal(xb,H*.50,-PI/2,H*.40,46)),14,.5);R.add(lambda p:p.poly(petal(xb,H*.46,PI/2,H*.28,36)),12,.5)
def s_niche(R):
    ground(R,10);n=8;w=R.W/n;H=R.H
    for k in range(n):
        x0=k*w;x=(k+.5)*w
        def pil(p):
            p.rect(x0-20,30,x0+20,H-30)
        R.add(pil,8,.45)
        for y,ww in((34,34),(58,28),(H*.42,27),(H*.46,30),(H-58,28),(H-36,36)): R.add(lambda p:p.rect(x0-ww,y-9,x0+ww,y+9),7,.7)
        R.add(lambda p:p.circ(x0,H*.24,17),15,.85,tag=1)
        for j in range(8): R.add(lambda p:p.poly(petal(x0,H*.70,j*PI/4,24,14)),7,.65,tag=1)
        arch=[(x+80*math.cos(t),H*.36+62*math.sin(t)*(1+.12*abs(math.sin(4.5*t)))) for t in np.linspace(PI,2*PI,60)]
        R.add(lambda p:p.line([(x-80,H-34)]+arch+[(x+80,H-34)],15),7,.7)
        R.add(lambda p:p.line([(x-66,H-34),(x-66,H*.37)]+[(x+(q[0]-x)*.82,H*.36+(q[1]-H*.36)*.8) for q in arch]+[(x+66,H-34)],6),3,.45)
        def pot(p):
            p.ell(x,H*.70,46,40);p.rect(x-20,H*.565,x+20,H*.62);p.ell(x,H*.565,32,8);p.poly([(x-22,H*.79),(x+22,H*.79),(x+34,H*.855),(x-34,H*.855)])
        R.add(pot,30,.9,tag=1)
        for j in(-2,-1,0,1,2): R.add(lambda p:p.poly(petal(x,H*.56,-PI/2+j*.42,H*.20,30)),10,.6)
        for s in(-1,1): R.add(lambda p:p.line(bez((x+s*20,H*.57),(x+s*66,H*.55),(x+s*62,H*.68),(x+s*52,H*.76)),np.linspace(12,5,24)),5,.55)
        R.add(lambda p:p.line([(x-45,H*.70),(x+45,H*.70)],7),4,.14,mode='add')
        R.add(lambda p:p.poly(petal(x,H*.19,-PI/2,44,44)),14,.8,tag=1)
        for s in(-1,1): R.add(lambda p:p.line(spiral(x+s*52,H*.125,24,5,PI/2,-s*1.1),np.linspace(11,6,40)),5,.55)
def s_flute(R):
    n=32;w=R.W/n
    for k in range(n): R.add(lambda p:p.rect((k+.08)*w,8,(k+.92)*w,R.H-8),w*.42,.8)
def s_mango(R):
    R.add(lambda p:p.rect(-9,0,R.W+9,14),6,.8,tag=1);n=24;w=R.W/n
    for k in range(n): R.add(lambda p:p.poly(petal((k+1)*w,8,PI/2,R.H*.72,w*.8)),12,.45)
    for k in range(n):
        x=(k+.5)*w;R.add(lambda p:p.poly(petal(x,8,PI/2,R.H*.92,w*.9)),15,.8,mode='over',tag=1)
        R.add(lambda p:p.line([(x,14),(x,R.H*.8)],[5,2]),3,.18,mode='add')
def trim():
    W=2048;hs=[];ts={1:[],2:[]};table={};y=0
    for n,h in STRIPS:
        R=Relief(W,h);globals()['s_'+n](R);hh=R.height();e=6
        hs.append(hh);[ts[t].append(R.tags(t)) for t in(1,2)]
        table[n]=[round(1-(y+h-2)/W,5),round(1-(y+2)/W,5),h];y+=h
    H=np.vstack(hs);t1,t2=np.vstack(ts[1]),np.vstack(ts[2])
    fine=fbm(W,W,5,64,3)*.05;Hn=H+fine*.6
    ao=np.clip(cavity(H,(4,12),1.5)*.75+.25*cavity(H,(30,),1.4),.12,1)
    save('trim_normal',normal(Hn,13),93)
    save('trim_orm',orm(ao,np.clip(.62+.25*(1-ao)+fine*2-.1*H,0,1),t1),92)
    g=np.clip(.62+.38*ao+.10*(H-.4)+(fbm(W,W,6,6,5)-.5)*.16,0,1.06)
    c=g[...,None]*col(255,249,240)*(1-(1-ao)[...,None]*col(.10,.22,.34))
    save('trim_color',c,90)
    save('trim_mask',np.dstack([t1,t2,H/H.max()])*255,90)
    json.dump(table,open('data/trim_table.json','w'),indent=1)
# ------------------------------------------------------------------ tileable panels
def ashlar():
    W=2048;R=Relief(W,W,1,True,True);r=np.random.default_rng(4);tone=np.zeros((W,W),np.float32);rows=8;h=W/rows
    for j in range(rows):
        xs=np.cumsum(r.uniform(.8,1.3,6));xs=xs/xs[-1]*W;off=r.uniform(0,W);prev=0
        for x in xs:
            a,b=prev+off,x+off;m=R.mask(lambda p:p.rect(a+2,j*h+2,b-2,(j+1)*h-2));R.add(m,7,.5,shape=smooth);tone[m]=r.uniform(-1,1);prev=x
    n=fbm(W,W,7,8,11);n2=fbm(W,W,4,96,12);bed=fbm(W,W,6,4,13,ax=4);H=R.h+n2*.10+n*.10;ao=cavity(R.h,(3,8),1.2)
    g=np.clip(.80+tone*.045+(n-.5)*.18+(bed-.5)*.12,0,1)[...,None]
    c=g*col(255,246,232)*(1+tone[...,None]*col(.012,0,-.02))*(.55+.45*ao[...,None])
    save('ashlar_color',c,86);save('ashlar_normal',normal(H,5),88);save('ashlar_orm',orm(ao,np.clip(.66+.2*(n-.5)+.12*n2,0,1),np.zeros_like(ao)),85)
def marble():
    W=1024;a=fbm(W,W,7,3,21);b=fbm(W,W,6,5,22);v=1-np.abs(2*fbm(W,W,6,3,23)-1);v2=1-np.abs(2*fbm(W,W,7,6,24)-1)
    vein=np.clip(v**22*.8+v2**34*.45,0,1)[...,None];g=(.93+.05*(a-.5)+.05*(b-.5))[...,None]
    c=g*col(255,252,246)*(1-vein*col(.20,.17,.12));save('marble_color',c,88)
    save('marble_orm',orm(np.ones((W,W)),np.clip(.20+.12*b+.1*vein[...,0],0,1),np.zeros((W,W))),85)
def flower8(p,x,y,r,n=8,w=.62,rot=0):
    for j in range(n): p.poly(petal(x,y,rot+j*2*PI/n,r,r*w))
def emerald():
    """white marble floor inlaid with emerald, lapis and gold (SB 10.50.52 maha-marakata sthala)"""
    W=2048;R=Relief(W,W,1,True,True);c=W/2;g=W/2
    def star(p,x,y,r,k=8,q=.70): p.poly([(x+(r if i%2==0 else r*q)*math.cos(i*PI/k+PI/k*0),y+(r if i%2==0 else r*q)*math.sin(i*PI/k)) for i in range(2*k)])
    em=np.zeros((W,W));gd=em.copy();lp=em.copy();rb=em.copy()
    def L(a,f): a[R.mask(f)]=1
    def U(a,f): a[R.mask(f)]=0
    for x,y in((0,0),(c,c)):
        L(gd,lambda p:star(p,x,y,470));L(em,lambda p:star(p,x,y,452));L(gd,lambda p:star(p,x,y,372));U(gd,lambda p:star(p,x,y,358));U(em,lambda p:star(p,x,y,372))
        L(em,lambda p:flower8(p,x,y,300,8,.55));L(gd,lambda p:flower8(p,x,y,314,8,.60));
        L(lp,lambda p:flower8(p,x,y,250,8,.34,PI/8));L(rb,lambda p:flower8(p,x,y,150,8,.5));L(gd,lambda p:p.circ(x,y,60));L(rb,lambda p:p.circ(x,y,40))
    for x,y in((c,0),(0,c)):
        L(gd,lambda p:star(p,x,y,232,4,.55));L(em,lambda p:star(p,x,y,214,4,.52));L(gd,lambda p:flower8(p,x,y,110,8,.6));L(rb,lambda p:flower8(p,x,y,84,8,.5));L(gd,lambda p:p.circ(x,y,20))
    # layer: marble < gold < emerald < lapis < ruby < gold centres
    n=fbm(W,W,6,6,31);n2=fbm(W,W,6,20,32);v=(1-np.abs(2*fbm(W,W,6,4,33)-1))**24
    out=(.93+.05*(n-.5))[...,None]*col(250,246,236)*(1-v[...,None]*.13);rough=.16+.08*n;met=np.zeros((W,W))
    ctr=R.mask(lambda p:[p.circ(x,y,60) for x,y in((0,0),(c,c))]+[p.circ(x,y,20) for x,y in((c,0),(0,c))]);ctr2=R.mask(lambda p:[p.circ(x,y,40) for x,y in((0,0),(c,c))])
    pet=R.mask(lambda p:[flower8(p,x,y,300,8,.55) for x,y in((0,0),(c,c))])
    def put(m,colr,ro,me,k=.35):
        nonlocal out,rough,met
        m=ndi.gaussian_filter(m.astype(np.float32),.8,mode='wrap')[...,None];out=out*(1-m)+m*colr*(1-k/2+k*n2[...,None]);rough=rough*(1-m[...,0])+m[...,0]*ro;met=met*(1-m[...,0])+m[...,0]*me
    G=col(222,170,78);E=col(10,118,78);put(gd,G,.26,1);put(em*(1-0),E,.08,0,.9);put(pet,E*1.05,.08,0,.9)
    ring=R.mask(lambda p:[star(p,x,y,372) for x,y in((0,0),(c,c))])&~R.mask(lambda p:[star(p,x,y,358) for x,y in((0,0),(c,c))]);put(ring,G,.26,1)
    put(lp,col(30,62,140),.10,0,.8);put(rb,col(150,18,42),.08,0,.7);put(ctr,G,.26,1);put(ctr2,col(150,18,42),.08,0,.7)
    save('emerald_color',out,90);save('emerald_orm',orm(np.ones((W,W)),rough,met),88)
def sapphire():
    """sapphire wall with gold creeper lattice and gems (SB 10.69.9)"""
    W=1024;R=Relief(W,W,2,True,True);w=W/2
    for i in range(2):
        for j in range(4):
            x=(i+(j%2)*.5)*w+w/4;y=(j+.5)*W/4
            for s in(-1,1):
                R.add(lambda p:p.line(bez((x,y+W/4),(x+s*w*.62,y+W*.12),(x+s*w*.62,y-W*.12),(x,y-W/4)),9),4.5,.6,tag=1)
                R.add(lambda p:p.line(spiral(x+s*w*.18,y+40,44,9,PI/2,-s*1.15),np.linspace(9,5,40)),4,.5,tag=1)
                R.add(lambda p:p.poly(petal(x+s*w*.18,y-34,-PI/2+s*.6,54,26)),8,.45,tag=1)
            for k in range(8): R.add(lambda p:p.poly(petal(x,y-10,k*PI/4,62,34)),11,.75,tag=1)
            R.add(lambda p:p.circ(x,y-10,20),18,1.1,tag=2);R.add(lambda p:p.circ(x,y+W/4,11),10,.9,tag=2)
    H=R.height();g,j=R.tags(1),R.tags(2);n=fbm(W,W,6,5,41);cr=fbm(W,W,3,14,42)
    base=(.55+.7*n+.35*(cr>.55))[...,None]*col(20,46,122);ao=cavity(H,(3,9),1.0)
    c=base*(1-g[...,None])+g[...,None]*col(226,176,84);c=c*(1-j[...,None])+j[...,None]*col(176,24,46);c=c*(.45+.55*ao[...,None])
    save('sapphire_color',c,90);save('sapphire_normal',normal(H+cr*.05,8),90);save('sapphire_orm',orm(ao,np.clip(.14+.10*n+.14*g,0,1),g),88)
def coral():
    """coral pillars inlaid with vaidurya (SB 10.69.9)"""
    W=1024;R=Relief(W,W,2,True,True)
    for i in range(4):
        x=(i+.5)*W/4
        for s in(-1,1): R.add(lambda p:p.line([(x+s*52*math.sin(2*PI*t),t*W) for t in np.linspace(-.02,1.02,120)],8),4,.5,tag=1)
        for j in range(2):
            for q,rr in((.25,46),(0,30)):
                y=(j*.5+q)*W
                for k in range(6): R.add(lambda p:p.poly(petal(x,y,k*PI/3+PI/6,rr,rr*.62)),9,.6,tag=1)
                R.add(lambda p:p.ell(x,y,rr*.36,rr*.46),14,1,tag=2)
    H=R.height();g,j=R.tags(1),R.tags(2);n=fbm(W,W,6,6,51)
    yy=np.linspace(0,1,W)[:,None];c=(.80+.35*n)[...,None]*col(196,62,48);c=c*(1-g[...,None])+g[...,None]*col(230,182,92);c=c*(1-j[...,None])+j[...,None]*col(150,176,96);ao=cavity(H,(3,9),1.0)
    save('coral_color',c*(.5+.5*ao[...,None]),90);save('coral_normal',normal(H,8),90);save('coral_orm',orm(ao,np.clip(.24+.12*n+.05*g,0,1),g),88)
def jali():
    W=1024;R=Relief(W,W,2,True,True);n=4;w=W/n
    solid=np.zeros((W*2,W*2),bool)
    def lat(p):
        for i in range(n):
            for j in range(n):
                x,y=(i+.5)*w,(j+.5)*w;r=w*.40
                q=[(x+r*math.cos(k*PI/4+PI/8),y+r*math.sin(k*PI/4+PI/8)) for k in range(9)];p.line(q,17)
                for k in range(8): p.line([(x,y),q[k]],10);p.line([q[k],(x+w*.72*math.cos(k*PI/4+PI/8),y+w*.72*math.sin(k*PI/4+PI/8))],13)
                for k in range(8): p.poly(petal(x,y,k*PI/4,w*.22,w*.12))
                p.circ(x,y,16);p.circ(i*w,j*w,20)
    m=R.add(lat,8,.8);H=R.height();a=R.down(m.astype(np.float32));ao=cavity(H,(3,8),.8)
    c=np.dstack([np.full((W,W,3),255.)*(.70+.30*ao[...,None])*col(1,.98,.95),a*255]);save('jali_color',c,90);save('jali_normal',normal(H,7),88)
def paving():
    W=2048;R=Relief(W,W,1,True,True);r=np.random.default_rng(7);tone=np.zeros((W,W),np.float32);n=8;s=W/n
    for i in range(n):
        for j in range(n):
            if (i+j)%2==0:
                x,y=i*s,j*s;m=R.mask(lambda p:p.poly([(x+s/2,y-s/2+5),(x+3*s/2-5,y+s/2),(x+s/2,y+3*s/2-5),(x-s/2+5,y+s/2)]));R.add(m,7,.45,shape=smooth);tone[m]=r.uniform(-1,1)
    n1=fbm(W,W,7,6,61);n2=fbm(W,W,4,80,62);dirt=fbm(W,W,6,4,63);ao=cavity(R.h,(3,8),1.3)
    g=np.clip(.82+tone*.07+(n1-.5)*.18-(dirt>.62)*.03,0,1)[...,None];c=g*col(250,236,214)*(1+tone[...,None]*col(.02,0,-.03))*(.55+.45*ao[...,None])
    save('paving_color',c,86);save('paving_normal',normal(R.h+n2*.08+n1*.12,4),88);save('paving_orm',orm(ao,np.clip(.50+.25*(n1-.4)+.3*(1-ao)+.1*n2,0,1),np.zeros((W,W))),85)
def ceiling():
    """great lotus mandala, one non-tiling tile, for domes and halls"""
    W=2048;R=Relief(W,W,1,False,False);c=W/2
    for i,(r0,r1,n,h) in enumerate(((860,1010,48,.4),(690,860,32,.55),(520,690,24,.7),(350,520,16,.85),(170,350,12,1.0),(40,180,8,1.2))):
        R.add(lambda p:p.circ(c,c,r1+6),9,.12,base=h-.35);
        for k in range(n): R.add(lambda p:p.poly(petal(c,c,(k+.5)*2*PI/n,r1-r0,2*PI*r0/n*.98+8,r0=r0-6)),20,.30,base=h-.18)
        for k in range(n): R.add(lambda p:p.poly(petal(c,c,k*2*PI/n,r1-r0-8,2*PI*r0/n*.92+8,r0=r0-6)),24,.34,base=h-.05,tag=1)
        for k in range(n*2): R.add(lambda p:p.circ(c+(r0-2)*math.cos(k*PI/n),c+(r0-2)*math.sin(k*PI/n),max(5,PI*r0/n*.36)),10,.2,base=h+.12,tag=2)
    R.add(lambda p:p.circ(c,c,46),40,.6,base=1.2,tag=2)
    H=R.h;g=(R.tag==1).astype(np.float32);j=(R.tag==2).astype(np.float32);ao=np.clip(cavity(H,(4,12,30),.8),.15,1);n=fbm(W,W,6,6,71)
    rr=np.hypot(*(np.mgrid[0:W,0:W]-c))/c;ring=((rr*7).astype(int)%2)[...,None]
    base=(.8+.3*n)[...,None]*(ring*col(150,36,44)+(1-ring)*col(24,72,110));gl=col(236,190,104)*(.85+.2*n)[...,None];edge=np.clip(1-H*0,0,1)
    e=ndi.distance_transform_edt(g>0);inner=np.clip((e-7)/2,0,1)[...,None];pc=inner*(ring*col(238,222,196)+(1-ring)*col(196,70,72))+(1-inner)*gl
    cc=base*(1-g[...,None])+g[...,None]*pc;cc=cc*(1-j[...,None])+j[...,None]*gl
    save('ceiling_color',cc*(.35+.65*ao[...,None]),90);save('ceiling_normal',normal(H,7),90);save('ceiling_orm',orm(ao,np.clip(.45+.1*n,0,1),np.clip((g*(1-inner[...,0]))+j,0,1)),88)
def jewelroof():
    """overlapping scale tiles with gem insets (SB 10.50.52 ratna-kuta)"""
    W=1024;R=Relief(W,W,2,True,False);n=8;w=W/n;r=np.random.default_rng(9);cid=np.zeros((W*2,W*2));tn=np.zeros((W*2,W*2))
    for j in range(2*n+2,-3,-1):
        for i in range(n):
            x=(i+(j%2)*.5+.5)*w;y=j*w/2;f=lambda p:(p.circ(x,y,w*.52),p.rect(x-w*.52,y-w*.5,x+w*.52,y))
            yy=y
            m=R.mask(f);h=R.edt(m);prof=.35+.35*smooth(h/18)+.0
            grad=(np.mgrid[0:W*2,0:W*2][0]/2-y)%W;grad=np.where(grad>W/2,grad-W,grad)
            hh=prof+grad/w*.55;R.h=np.where(m,hh,R.h);k=((i*7+(j%(2*n))*3)%5);cid=np.where(m,k,cid);tn=np.where(m,np.random.default_rng((i%n)*100+(j%(2*n))).random(),tn);cid=np.where(m&(h<9),9,cid)
            g=R.mask(lambda p:p.poly(petal(x,y+w*.34,-PI/2,w*.42,w*.26)));R.h=np.where(g,R.h+.3*dome(R.edt(g)/20),R.h);cid=np.where(g,8,cid)
    P=np.zeros((W*2,W*2,3),np.float32)
    for k,cc in{0:(158,34,48),1:(178,52,44),2:(20,96,86),3:(166,40,60),4:(28,62,120),9:(228,176,84),8:(240,196,108)}.items(): P[cid==k]=cc
    P*=(.8+.4*tn)[...,None];n1=fbm(W,W,5,8,81);H=R.height();P=P.reshape(W,2,W,2,3).mean((1,3));met=R.down((cid>=8).astype(np.float32));ao=cavity(H,(3,9),1.3)
    save('jewelroof_color',P*(.5+.5*ao[...,None])*(.85+.3*n1[...,None]),90);save('jewelroof_normal',normal(H,9),90);save('jewelroof_orm',orm(ao,np.clip(.22+.15*n1,0,1),met),88)
def goldleaf():
    """beaten gold sheet with fine repousse"""
    W=1024;R=Relief(W,W,2,True,True);n=4;w=W/n
    for i in range(n):
        for j in range(n):
            for ox,oy,q in((.5,.5,1),(0,0,.8)):
                x,y=(i+ox)*w,(j+oy)*w
                for k in range(8): R.add(lambda p:p.poly(petal(x,y,k*PI/4+(q<1)*PI/8,w*.34*q,w*.17*q)),9,.45)
                R.add(lambda p:p.circ(x,y,w*.08*q),11,.7)
            for k in range(8):
                x,y=(i+k/8)*w,(j)*w;R.add(lambda p:p.circ((i+.5)*w+w*.44*math.cos(k*PI/4+PI/8),(j+.5)*w+w*.44*math.sin(k*PI/4+PI/8),6),6,.4)
    H=R.height();a=fbm(W,W,6,10,91);b=fbm(W,W,4,40,92);ao=cavity(H,(3,9),1.0);c=(.84+.20*a)[...,None]*col(255,250,242)*(.62+.38*ao[...,None]*col(1,.96,.86))
    save('gold_color',c,88);save('gold_normal',normal(H+b*.10+a*.35,7),90);save('gold_orm',orm(ao,np.clip(.24+.26*a*b*2+.18*(1-ao),0,1),np.ones((W,W))),88)
def brocade():
    W=1024;R=Relief(W,W,2,True,True);n=4;w=W/n
    for i in range(n):
        for j in range(n):
            x,y=(i+(j%2)*.5+.25)*w,(j+.5)*w
            for k in range(8): R.add(lambda p:p.poly(petal(x,y,k*PI/4,w*.24,w*.13)),8,.6,tag=1)
            R.add(lambda p:p.circ(x,y,10),9,.8,tag=2)
            for s in(-1,1): R.add(lambda p:p.poly(petal(x+w*.5,y+s*8,s*PI/2,w*.26,w*.13)),8,.5,tag=1)
    g=np.clip(R.tags(1)+R.tags(2),0,1);yy,xx=np.mgrid[0:W,0:W];wv=.5+.5*np.sin(xx*PI/2)*np.sin(yy*PI/2);n1=fbm(W,W,5,8,95)
    save('brocade_color',np.dstack([(.80+.14*wv+.12*(n1-.5))*255*(1-g)+g*255,(.80+.14*wv+.12*(n1-.5))*255*(1-g)+g*205,(.80+.14*wv+.12*(n1-.5))*255*(1-g)+g*120,]),88)
    save('brocade_mask',np.dstack([g*255]*3),88)
def ground_tex():
    W=2048;a=fbm(W,W,8,6,101);b=fbm(W,W,5,64,102);d=fbm(W,W,6,3,103);r=np.random.default_rng(5);bl=ndi.gaussian_filter(r.random((W,W)).astype(np.float32),(3.2,.7),mode='wrap');bl=(bl-bl.min())/(bl.max()-bl.min())
    m=np.clip(.3+.9*d,0,1)[...,None];c=(m*col(86,116,44)+(1-m)*col(124,132,58))*(.45+.55*a[...,None]+.65*(bl[...,None]-.4));save('grass_color',c,86);save('grass_normal',normal(bl*1.0+b*.5,6),86)
    W=1024;a=fbm(W,W,8,6,111);b=fbm(W,W,4,100,112);c=(.72+.35*a+.2*(b-.5))[...,None]*col(226,200,158);save('sand_color',c,86);save('sand_normal',normal(a*2+b*.3,5),86)
def wood():
    """carved door leaf: 1 tile = one leaf 1:2"""
    W,H=512,1024;R=Relief(W,H,2,True,True);
    for j in range(4):
        y=(j+.5)*256;R.add(lambda p:p.rect(26,y-112,W-26,y+112),10,.4)
        for k in range(8): R.add(lambda p:p.poly(petal(W/2,y,k*PI/4,96,50)),14,.45,base=.35,tag=1)
        R.add(lambda p:p.circ(W/2,y,24),22,.5,base=.6,tag=1)
        for sx in(-1,1):
            for sy in(-1,1): R.add(lambda p:p.line(spiral(W/2+sx*150,y+sy*60,40,8,PI/2*sy,sx*sy*1.1),np.linspace(12,6,40)),6,.3,base=.35)
    for y in range(0,H,256):
        for i in range(8): R.add(lambda p:p.circ((i+.5)*64,y,13),12,.7,tag=1)
    h=R.height();g=R.tags(1);gr=fbm(H,W,7,24,121,ax=1);gr=ndi.gaussian_filter1d(gr,14,axis=0,mode='wrap');ao=cavity(h,(3,9),1.0)
    c=(.6+.7*gr)[...,None]*col(104,58,32)*(1-g[...,None])+g[...,None]*col(226,176,92);save('door_color',c*(.45+.55*ao[...,None]),88);save('door_normal',normal(h+gr*.12,8),88);save('door_orm',orm(ao,np.clip(.5-.2*g,0,1),g),86)
def water():
    W=1024;r=np.random.default_rng(77);out=np.zeros((W,W),np.float32);yy,xx=np.mgrid[0:W,0:W]/W
    for i in range(110):
        k=int(2+38*r.random()**1.7);th=r.normal(.5,1.0);kx,ky=int(round(k*math.cos(th))),int(round(k*math.sin(th)));
        if kx==ky==0: continue
        ph=2*PI*(kx*xx+ky*yy)+r.random()*2*PI;out+=(1/(kx*kx+ky*ky)**.58)*(1-np.abs(np.sin(ph/1))*1.0)
    out/=out.std();save('water_normal',normal(out*1.6,5),92)
JOBS=[trim,ashlar,marble,emerald,sapphire,coral,jali,paving,ceiling,jewelroof,goldleaf,brocade,ground_tex,wood,water]
def run(n):
    import time;t=time.time();[f for f in JOBS if f.__name__==n][0]();return n,round(time.time()-t,1)
if __name__=='__main__':
    names=sys.argv[1:] or [f.__name__ for f in JOBS]
    with Pool(15) as p:
        for r in p.imap_unordered(run,names): print(*r,flush=True)
