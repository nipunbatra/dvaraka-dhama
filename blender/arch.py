"""All architecture and props. blender -b --factory-startup -P blender/arch.py -- name [name ...]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A={}
def asset(lods=(1.0,),**kw):
    def d(f): A[f.__name__]=(f,lods,kw); return f
    return d
G='gold_plain'
# ============================================================ gateway and walls
@asset((1,.32,.12),ao_dist=9)
def gate(b):
    """SB 10.50.51: gateways with upper storeys of crystal and golden pinnacles"""
    for sx in(-1,1):
        with b.at(sx*13.2,0,0):
            P=ratha(15.4,17,2,.045); z=tier_mould(b,P,0,'stone',1.55); 
            z=storey(b,P,z,7.2,'stone',win=4.2,eave=0,par=False,frieze='scroll'); z=storey(b,scale(P,.97),z,6.2,'stone',win=3.9,eave=1.4,par=True)
            for a in(0,PI):
                with b.at(0,0,0,a):
                    with b.at(0,-8.75,10.2): jharokha(b,4.6,4.0,1.9,'marble')
            with b.at(sx*7.9,0,10.2,sx*PI/2): jharokha(b,4.4,4,1.7,'marble')
            P2=ratha(11.6,12.6,2,.045); z=storey(b,P2,z,5.6,'marble','crystal',3.2,'gold',eave=1.3)
            for x in(-1,1):
                for y in(-1,1):
                    with b.at(x*6.0,y*6.8,z-5.6): chhatri(b,1.25,3.0,6,'marble','coral',rail=False)
            z=storey(b,ngon(8,4.7),z,4.6,'marble','crystal',3,'gold',eave=1.1,par=False)
            with b.at(z=z+.2): lotus_dome(b,4.6,5.2,'gold',32)
    # bridge over the passage
    w=11.0
    for y in(-6.6,6.6):
        with b.at(0,y,0): cusp_arch(b,w,9.6,4.4,15.4,1.6,'stone',9); 
        with b.at(0,y,0): cusp_arch(b,w-1.1,9.5,4.0,15,.5,'gold',9,fill=False)
        for sx in(-1,1):
            with b.at(sx*4.95,y,0): pillar(b,9.7,.55,'marble','coral',rich=2)
    b.cap(rect(w+.6,13),14.6,'ceiling',False,uvfit=True); b.sweep(rect(w+.4,14.9),[(0,15.4,0,16.6,'stone_trim','gaja'),(0,16.6,.2,16.8,G)])
    z=storey(b,rect(12.4,15),16.8,6.4,'stone',win=3.2,eave=1.4,frieze='swag')
    with b.at(0,-7.5,17.6): jharokha(b,5.0,4.2,1.7,'marble')
    with b.at(0,7.5,17.6,PI): jharokha(b,5.0,4.2,1.7,'marble')
    z=storey(b,rect(12.6,11.4),z,5.0,'marble','crystal',2.8,'gold',eave=1.2)
    with b.at(z=z+.1): shala(b,13.2,9.4,5.8,'gold',7)
    # great open doors
    for sx in(-1,1):
        with b.at(sx*5.45,3.6,0,-sx*1.42): 
            for y,f in((0,1),(.28,-1)):
                P=[[(0,y,0),(-sx*5.0,y,0)],[(0,y,12.6),(-sx*5.0,y,12.6)]]; U=[[(0,0),(2,0)],[(0,2.5),(2,2.5)]]; fl=(sx<0)==(f>0)
                b.grid(P if fl else [r[::-1] for r in P],U if fl else [r[::-1] for r in U],'door',False)
            b.tube([(-sx*5.0,.14,0),(-sx*5.0,.14,12.6)],.16,G,8)
    # guardian lamp niches at the feet
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*13.2,sy*9.6,0,0 if sy<0 else PI):
                b.box(0,-.9,0,3.6,2.4,3.4,'stone',strip=None); b.sweep(rect(3.64,2.44,0,-.9),[(0,2.2,0,3.4,'stone_trim','niche')])
                with b.at(0,-.9,3.4): chhatri(b,1.2,2.6,6,'marble','coral',rail=False)
def _wallsec(b,P,h,mat='stone',closed=True):
    b.sweep(P,[(1.1,0,1.0,.9,mat),(1.0,.9,.8,1.5,mat+'_trim','lotus'),(.8,1.5,.8,2.7,mat+'_trim','gaja'),(.8,2.7,.95,2.85,G),(.95,2.85,.6,3.1,mat),(.6,3.1,.12,h-2.4,mat),(.12,h-2.4,.12,h-1.3,mat+'_trim','swag'),(.12,h-1.3,.55,h-.7,mat+'_trim','lotus'),(.55,h-.7,.55,h-.45,G),(.55,h-.45,.3,h-.4,mat),(.3,h-.4,.3,h+.35,mat),(.3,h+.35,-.35,h+.35,mat),(-.35,h+.35,-.35,h-.2,mat)],closed)
@asset((1,.32,.12),ao_dist=5)
def wall_seg(b):
    """24 m of rampart along X"""
    h=12; L=24; P=[(-L/2,-2.6),(L/2,-2.6)]; _wallsec(b,P,h,closed=False); _wallsec(b,[(L/2,2.6),(-L/2,2.6)],h,closed=False); b.cap(rect(L,5.2),h-.2,'stone')
    for i in range(6):
        with b.at(-10+i*4,-2.72,4.0): b.box(0,-.10,0,.55,.35,5.4,'stone'); b.box(0,-.14,4.6,.75,.45,.5,'stone')
    merlons(b,[(-L/2,-2.9),(L/2,-2.9)],h+.35,1.6,1.7)
@asset((1,.32,.12),ao_dist=6)
def bastion(b):
    P=ngon(20,6.4); h=14; _wallsec(b,P,h); b.cap(P,h-.2,'stone'); merlons(b,ngon(20,6.7),h+.35,1.9,1.8)
    with b.at(z=h-.2): 
        b.lathe([(4.3,0),(4.3,2.2),(4.0,2.3)],'stone',20)
        with b.at(z=2.3): chhatri(b,3.7,5.2,8,'marble','coral',dome='gold')
@asset((1,.4),ao_dist=3)
def torana(b):
    """free-standing makara-torana spanning a road (SB 1.11.13)"""
    w=11
    for sx in(-1,1):
        for y in(-.95,.95):
            with b.at(sx*w/2,y,0): pillar(b,9.0,.50,'marble','coral',rich=2)
        b.box(sx*w/2,0,0,2.0,3.6,.5,'stone')
    P=rect(w+2.6,2.9); z=beam(b,P,9.0,'marble',.3); b.cap(P,9.02,'marble',False); b.cap(rect(w+3,3.3),z,'marble')
    cusp_arch(b,w-1.4,6.9,1.9,9.0,.45,'marble',9)
    for k,(ww,zz) in enumerate(((w*.92,z+.15),(w*.62,z+1.95))): 
        b.box(0,0,zz,ww,.9,.35,'marble'); b.sweep(rect(ww+.02,.92),[(0,zz,0,zz+.35,'gold_trim','beads')]); 
        if k==0:
            for x in np.linspace(-ww*.45,ww*.45,7): 
                with b.at(x,0,zz+.35): b.lathe([(.16,0),(.22,.2),(.13,.4),(.18,1.0),(.24,1.2),(.24,1.45)],G,10)
        else:
            with b.at(0,0,zz+.35): b.extrude([(-ww*.42,0),(ww*.42,0),(ww*.36,.5),(ww*.22,.8),(ww*.16,1.5),(0,2.2),(-ww*.16,1.5),(-ww*.22,.8),(-ww*.36,.5)],-.3,.3,'gold')
            with b.at(0,0,zz+2.5): kalasha(b,1.5)
    for sx in(-1,1):
        with b.at(sx*w*.50,0,z+.1): lotus_dome(b,1.15,1.2,'gold',16)
# ============================================================ houses
def _pots(b,w,y,z=0):
    for sx in(-1,1):
        with b.at(sx*w,y,z): kalasha(b,1.7)
def _house(b,w,d,hs,mat,roof,shaft='coral',gl='crystal',jh=((0,1),),tower=1,setb=.88):
    P=ratha(w,d,1,.05); z=tier_mould(b,P,0,mat,.9,False); z0=z; q=P
    for i,h in enumerate(hs):
        z=storey(b,q,z,h,mat,win=2.9,eave=.9 if i==len(hs)-1 or i==0 else .5,par=i==len(hs)-1 or setb<.95,glass=gl); q2=scale(q,setb if i<len(hs)-1 else 1); q=q2 if i<len(hs)-1 else q
    fy=-(d/2+d*.05*.5)
    n=int(z0/.22)
    with b.at(0,fy-.55-n*.36,0): stairs(b,2.6,n,z0/n,.36,mat)
    with b.at(0,fy-.04,z0): door(b,1.9,3.0,mat,cusps=5)
    if b.Q>.3: _pots(b,1.9,fy-.25,z0)
    for x,lv in jh:
        zz=z0+sum(hs[:lv])+.9; k=setb**lv
        for rot,yy in((0,-(d*1.05/2)*k),):
            with b.at(x,yy+.05,zz): jharokha(b,2.7 if x==0 else 2.3,2.9,1.2,'marble',shaft)
    for sx in(-1,1):
        with b.at(sx*(w*1.05/2)*setb,0,z0+hs[0]+.8,sx*PI/2): jharokha(b,2.4,2.8,1.1,'marble',shaft)
    k=setb**(len(hs)-1); W,D=w*k,d*k
    with b.at(0,0,z+.05):
        if roof=='dome':
            z2=storey(b,ngon(8,min(W,D)*.27),0,3.0,'marble','crystal',2.4,'gold',eave=.8,par=False)
            with b.at(z=z2+.1): lotus_dome(b,min(W,D)*.27,min(W,D)*.27,'gold' if gl=='crystal' else 'jewelroof',24)
        elif roof=='shala':
            z2=storey(b,rect(W*.62,D*.46),0,2.9,'marble','crystal',2.4,'gold',eave=.8,par=False)
            with b.at(z=z2+.1): shala(b,W*.62,D*.46,D*.24,'jewelroof',5)
        elif roof=='samv':
            z2=storey(b,rect(W*.5,D*.55),0,2.6,mat,None,2.4,eave=.8,par=False)
            with b.at(z=z2+.1): samvarana(b,W*.52,D*.36,5,mat,D*.57)
    if tower:   # every residence had its watch-tower and household shrine (SB 10.50.53)
        with b.at(W*.36,D*.34,z): 
            b.box(0,0,0,2.3,2.3,3.4,mat,strip=None); b.sweep(rect(2.32,2.32),[(0,2.6,0,3.4,mat+'_trim','swag')])
            with b.at(z=3.4): chhatri(b,1.25,2.9,6,'marble',shaft,rail=False)
        with b.at(-W*.34,D*.30,z): 
            b.box(0,0,0,1.9,1.9,1.5,mat); 
            with b.at(z=1.5): shikhara(b,1.8,3.6,mat,8,0)
    for sx in(-1,1):
        with b.at(sx*W*.42,-D*.42,z): chhatri(b,.95,2.3,6,'marble',shaft,rail=False,dome='gold')
@asset((.80,.30,.12),ao_dist=4)
def house_a(b): _house(b,13,11,(4.6,4.0,3.8),'marble','dome',jh=((0,1),(-3.6,2),(3.6,2)))
@asset((.80,.30,.12),ao_dist=4)
def house_b(b): _house(b,15,12,(4.8,4.2),'stone','shala',jh=((-4.2,1),(4.2,1),(0,1)))
@asset((.80,.30,.12),ao_dist=4)
def house_c(b): _house(b,12,12,(4.6,4.0,3.6),'rose','samv',shaft='marble',jh=((0,1),(0,2)))
@asset((.80,.30,.12),ao_dist=4)
def house_d(b): _house(b,17,13,(5.0,4.4,4.0),'marble','shala',jh=((-4.6,1),(4.6,1),(0,2)),setb=.84)
@asset((.80,.30,.12),ao_dist=4)
def house_e(b): _house(b,14,12,(4.8,4.2,3.8),'stone','dome',gl='gold',jh=((-3.4,1),(3.4,1),(0,2)))
# ============================================================ queens' palaces
def _tower(b,r,z,h1,h2,mat,wall,dome='gold',n=8):
    z=storey(b,ngon(n,r),z,h1,mat,wall,2.6,'gold',eave=1.0,par=True)
    with b.at(z=z): chhatri(b,r*.78,h2,n,mat,'coral',dome=dome)
@asset((.80,.30,.12),ao_dist=6)
def qpalace_a(b):
    P=ratha(40,28,2,.045); z=tier_mould(b,P,0,'marble',1.1); z0=z
    for i,(h,k) in enumerate(((6.2,1),(5.4,.88),(4.8,.72))): z=storey(b,scale(P,k),z,h,'marble',win=3.8,eave=1.2)
    with b.at(0,-15.1-.62-14*.42,0): stairs(b,8,14,z0/14,.42,'marble')
    with b.at(0,-15.0,z0): door(b,3.4,4.4,'marble')
    for x in(-12,-6,6,12):
        with b.at(x,-13.0,z0+7.0): jharokha(b,3.4,3.5,1.5)
    with b.at(0,-13.4,z0+7): jharokha(b,5.4,3.9,1.8)
    with b.at(z=z): 
        z2=storey(b,rect(13,9),0,4.4,'marble','crystal',2.8,'gold',eave=1.1)
        with b.at(z=z2+.1): shala(b,13,8,4.6,'gold',5)
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*17.6,sy*11.4,z0+6.2): _tower(b,2.7,0,5.6,4.2,'marble','crystal')
            with b.at(sx*11.4,sy*7.4,z): chhatri(b,1.7,3.4,8,'marble','coral')
@asset((.80,.30,.12),ao_dist=6)
def qpalace_b(b):
    P=ratha(34,34,2,.05); z=tier_mould(b,P,0,'rose',1.1); z0=z
    for i,(h,k) in enumerate(((6.0,1),(5.4,.84),(5.0,.64))): z=storey(b,scale(P,k),z,h,'rose',win=3.6,eave=1.2,frieze='scroll' if i%2 else 'niche')
    with b.at(0,-17.8-.62-14*.42,0): stairs(b,7,14,z0/14,.42,'rose')
    with b.at(0,-17.8,z0): door(b,3.2,4.4,'marble')
    for x in(-10,-5,5,10):
        with b.at(x,-15.0,z0+6.8): jharokha(b,3.2,3.4,1.5,'marble')
    with b.at(z=z): 
        z2=storey(b,ngon(16,6.6),0,5.0,'marble','crystal',2.6,'gold',eave=1.2)
        with b.at(z=z2): lotus_dome(b,6.0,6.6,'jewelroof',32)
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*14.6,sy*14.6,z0+6.0): _tower(b,2.6,0,5.0,4.0,'marble','crystal')
            with b.at(sx*11.4,sy*11.4,z0+11.4): chhatri(b,1.8,3.4,8,'marble','coral')
def _hanging_lamp(b,z0,z1):
    b.tube([(0,0,z0),(0,0,z1+.4)],.02,G,5); b.lathe([(0,z1+.45),(.10,z1+.40),(.16,z1+.30),(.44,z1+.24),(.50,z1+.16),(.36,z1+.02),(0,z1-.12)],G,18)
    for i in range(6): 
        with b.at(.40*math.cos(i*PI/3),.40*math.sin(i*PI/3),z1+.24): b.lathe([(.045,0),(.05,.05),(.02,.13),(0,.20)],'flame',6)
def _canopy(b,w,d,h,cloth='cloth_crimson'):
    """canopy hung with strands of pearls (SB 10.69.10)"""
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*w/2,sy*d/2,0): b.lathe([(.16,0),(.18,.15),(.10,.25),(.075,.6),(.12,.7),(.07,.8),(.06,h*.55),(.11,h*.57),(.06,h*.6),(.055,h-.2),(.12,h-.1),(.12,h)],G,14)
            with b.at(sx*w/2,sy*d/2,h+.1): kalasha(b,.8)
    n=14; m=14; P=np.array([[(w*(i/n-.5),d*(j/m-.5),h+.10+1.05*(max(0,math.sin(PI*i/n)*math.sin(PI*j/m))**.6)) for i in range(n+1)] for j in range(m+1)]); U=P[...,:2]/1.4
    b.grid(P,U,cloth,True); b.grid(P[:,::-1]-np.array([0,0,.03]),U[:,::-1],cloth,True)
    b.sweep(rect(w,d),[(.02,h-.10,.02,h+.12,'gold_trim','ratna'),(.02,h-.42,.02,h-.10,'gold_trim','mango')])
    if b.Q>.5:
        for (x0,y0),(x1,y1) in zip(rect(w,d),rect(w,d)[1:]+rect(w,d)[:1]):
            L=math.dist((x0,y0),(x1,y1)); k=int(L/.55)
            for i in range(k):
                pa=[(x0+(x1-x0)*(i+t)/k,y0+(y1-y0)*(i+t)/k,h-.42-.34*(1-(2*t-1)**2)) for t in np.linspace(0,1,9)]; 
                for p in pa[:-1]:
                    with b.at(*p): b.lathe([(0,-.028),(.028,0),(0,.028)],'pearl',6)
                with b.at(*pa[0]): b.lathe([(0,-.50),(.05,-.43),(.03,-.36),(.02,-.3),(.03,-.1),(.02,0)],'pearl',6)
def _throne(b,ivory='ivory'):
    """simhasana with cushions, back halo of lotus petals; deliberately empty of any figure"""
    b.box(0,0,0,3.2,2.2,.28,'marble'); b.sweep(rect(3.22,2.22),[(0,.02,0,.26,'gold_trim','ratna')]); b.box(0,.05,.28,2.7,1.8,.16,'gold')
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*1.05,sy*.62+.05,.44): b.lathe([(.15,0),(.19,.1),(.10,.2),(.14,.34),(.11,.46)],G,12)
    b.box(0,.05,.88,2.4,1.55,.16,ivory); b.sweep(rect(2.42,1.57,0,.05),[(0,.88,0,1.04,'gold_trim','lotus')])
    # cushion
    for (cx,cy,cz,w,d,h,m) in((0,0,1.04,2.1,1.25,.24,'cloth_crimson'),(-.78,.42,1.28,.62,.30,.36,'cloth_gold'),(.78,.42,1.28,.62,.30,.36,'cloth_gold')):
        n=10; g=np.linspace(-1,1,n+1); 
        for s in(1,-1):
            P=np.array([[(cx+w/2*x,cy+d/2*y,cz+h/2+s*h/2*((1-abs(x)**4)*(1-abs(y)**4))**.45) for x in g] for y in g]); b.grid(P[:,::s],P[:,::s,:2]/.9,m,True)
    b.extrude([(1.15*math.cos(a)*(1+.0),1.30+1.55*math.sin(a)**.9) for a in np.linspace(0,PI,25)],.72,.86,'cloth_crimson'); b.tube([(1.17*math.cos(a),.70,1.30+1.57*math.sin(a)**.9) for a in np.linspace(0,PI,33)],.075,G,10)
    for i in range(13):
        a=PI*i/12; b.push(Matrix.Translation((1.2*math.cos(a),.78,1.32+1.6*math.sin(a)**.9))@Matrix.Rotation(PI/2-a,4,'Y')); b.lathe([(.10,0),(.13,.10),(.08,.24),(0,.40)],G,8); b.pop()
    with b.at(0,.78,3.25): kalasha(b,.6)
    for sx in(-1,1):   # lion-headed arms suggested as scrolls
        b.tube([(sx*1.15,-.62+.03*i,1.04+.42*math.sin(i*.45)) for i in range(0,8)],.07,G,8); b.box(sx*1.15,.15,1.04,.14,1.1,.36,'gold')
    # lotus footstool
    with b.at(0,-1.55,0): b.lathe([(.52,0),(.56,.05),(.42,.16)],'marble',24); petals(b,.36,.03,14,.26,.16,'petal_pink'); petals(b,.26,.08,12,.2,.18,'petal_pink'); b.lathe([(.36,.20),(.30,.25),(0,.26)],'cloth_gold',20)
@asset((1,),ao_dist=2,maxlen=.8)
def tableau_throne(b):
    """Throne tableau: parasol, yak-tail fans, garland, flute with peacock feather. No figure is modelled."""
    _throne(b)
    b.tube([(0,1.0,0),(0,1.0,4.6)],.045,G,10)
    with b.at(0,.35,4.5):  # white parasol
        b.tube([(0,.65,.1),(0,.3,.35),(0,0,.42)],.04,G,8)
        n=32; b.lathe([(1.45,-.12),(1.40,.05),(1.15,.24),(.75,.38),(.3,.46),(0,.48)],'cloth_white',n,16,.02); b.lathe([(0,.40),(.7,.32),(1.12,.20),(1.40,-.02)],'cloth_white',n,16,.02); b.lathe([(1.46,-.34),(1.46,-.10)],'gold_trim',n,strip='mango')
        with b.at(z=.46): kalasha(b,.55)
        for i in range(24): 
            with b.at(1.43*math.cos(i*PI/12),1.43*math.sin(i*PI/12),-.34): b.lathe([(0,-.16),(.035,-.12),(.02,-.05),(0,0)],'pearl',6)
    for sx in(-1,1):  # chamaras on stands
        with b.at(sx*2.0,.1,0): b.lathe([(.26,0),(.20,.08),(.05,.14),(.035,1.2),(.06,1.25),(.03,1.3),(.03,1.7),(.07,1.75),(.05,1.85)],G,14); b.lathe([(.05,1.84),(.13,2.0),(.17,2.3),(.13,2.6),(.03,2.75)],'hair_white',20,20,.2)
    # flower garland on the seat
    b.tube([(.62*math.sin(t)*1.0,-.30-.18*math.cos(t),1.30+.03*math.sin(6*t)) for t in np.linspace(0,2*PI,40,endpoint=False)],.055,'petal_garland',8,True)
    # flute and peacock feather resting on the cushion
    b.tube([(-.42,-.05,1.31),(.42,.12,1.33)],.018,G,8)
@asset((1,),ao_dist=2,maxlen=.8)
def tableau_narada(b):
    """seat of honour with vina, water pot and foot-washing basin (SB 10.69.14-15)"""
    b.box(0,0,0,1.9,1.4,.42,'ivory'); b.sweep(rect(1.92,1.42),[(0,.04,0,.36,'gold_trim','scroll')]); b.box(0,0,.42,1.8,1.3,.14,'cloth_saffron')
    b.tube([(-.75,-.1,.80),(.95,.05,1.02)],.045,'wood_dark',10); 
    for x,z in((-.6,.72),(.72,.92)):
        with b.at(x,-.05,z-.16): b.lathe([(0,-.12),(.16,-.08),(.24,.05),(.20,.18),(.08,.26),(0,.27)],'wood_gourd',20)
    for i in range(12): 
        x=-.35+i*.085; b.box(x,-.06+.0,.85+x*.13,.012,.10,.05,G)
    with b.at(1.35,-.3,0): b.lathe([(.14,0),(.24,.12),(.26,.26),(.14,.40),(.10,.46),(.16,.50),(.15,.52)],G,20)
    with b.at(-.0,-1.2,0): b.lathe([(.30,0),(.34,.06),(.52,.20),(.56,.22),(.50,.18),(.28,.08),(0,.07)],G,28); b.lathe([(0,.15),(.44,.15)],'water_still',24)
@asset((1,),ao_dist=2,maxlen=.8)
def tableau_dice(b):
    """palace game board for the dice scene of SB 10.69.20"""
    b.box(0,0,0,2.4,2.4,.08,'cloth_crimson'); b.box(0,0,.08,1.3,1.3,.10,'ivory')
    for a in range(4):
        with b.at(0,0,.185,a*PI/2): b.box(0,-.42,0,.36,.44,.008,'cloth_saffron'); 
    for x,y in((.1,.05),(-.12,.0),(.02,-.1)): b.box(x,y,.19,.05,.16,.05,'ivory')
    for x,y,m in((.3,.4,'cloth_crimson'),(-.4,.3,'cloth_green'),(-.3,-.4,'cloth_gold'),(.42,-.3,'cloth_crimson'),(.42,.1,'cloth_green')):
        with b.at(x,y,.18): b.lathe([(.05,0),(.05,.03),(.02,.07),(.035,.11),(0,.14)],m,10)
    for x in(-1.7,1.7): 
        with b.at(x,0,0): b.lathe([(0,.0),(.42,.02),(.50,.14),(.42,.26),(0,.28)],'cloth_gold',24)
@asset((1,),ao_dist=2,maxlen=.8)
def tableau_yajna(b):
    """sacred fire altar with ladles and pots (SB 10.69.24, 10.70.6)"""
    for i,k in enumerate((2.4,1.9,1.4)): b.box(0,0,i*.18,k,k,.18,'stone'); b.sweep(rect(k+.02,k+.02),[(0,i*.18+.02,0,i*.18+.17,'stone_trim','lotus')])
    b.box(0,0,.54,.9,.9,.05,'ash')
    for a in range(4):
        with b.at(0,0,.6,a*PI/4+.2): b.tube([(-.38,0,0),(.38,0,.10)],.05,'wood_dark',8)
    for i,(x,y,h) in enumerate(((0,0,1.0),(.14,.06,.7),(-.13,.05,.75),(.02,-.13,.62),(-.05,.15,.6))):
        with b.at(x,y,.62): b.lathe([(.12*h,0),(.16*h,.12*h),(.10*h,.45*h),(.03*h,.8*h),(0,h)],'flame',10)
    for x,y in((1.7,.4),(1.7,-.4),(-1.7,.5)):
        with b.at(x,y,0): b.lathe([(.12,0),(.22,.12),(.24,.26),(.12,.40),(.16,.46)],G,18)
    b.tube([(-1.6,-.7,.06),(-1.0,-.3,.08)],.025,'wood_dark',6)
@asset((1,),ao_dist=2,maxlen=.8)
def tableau_cradle(b):
    """swinging cradle for the household scene of SB 10.69.23"""
    for sx in(-1,1):
        b.tube([(sx*1.3,-.5,0),(sx*1.2,0,2.4)],.06,G,8); b.tube([(sx*1.3,.5,0),(sx*1.2,0,2.4)],.06,G,8)
        with b.at(sx*1.2,0,2.4): kalasha(b,.5)
    b.tube([(-1.2,0,2.4),(1.2,0,2.4)],.05,G,8)
    for sx in(-1,1): b.tube([(sx*.65,0,2.38),(sx*.65,0,1.0)],.018,G,6)
    b.box(0,0,.62,1.5,.75,.08,'ivory'); b.sweep(rect(1.52,.77),[(0,.62,.06,1.0,'gold_trim','hamsa')]); b.sweep(rect(1.52,.77)[::-1],[(0,.62,-.06,1.0,'ivory')]); b.box(0,0,.70,1.4,.66,.14,'cloth_saffron')
    for i in range(5):
        with b.at(-.5+i*.25,0,2.3): b.lathe([(0,-.2),(.04,-.14),(.05,-.06),(0,0)],'petal_garland',8)
@asset((1,.32,.12),ao_dist=9)
def palace_rukmini(b):
    """SB 10.69.9-12: coral pillars with vaidurya, sapphire walls, shining floors, pearl canopies, peacocks on ornate ridges"""
    H0=3.6; B=ratha(104,58,2,.03); z=tier_mould(b,B,0,'marble',H0/2.5); b.cap(B,z,'paving',True); 
    parapet(b,[p for p in B],z,1.0,'marble',4.5) if 0 else None
    fy=-(58/2+58*.03)
    with b.at(0,fy-1.0-16*.42,0): stairs(b,26,16,z/16,.42,'marble')
    for sx in(-1,1):
        with b.at(sx*30,0,0): 
            E=[(-14,fy+.4+0),(16,fy+.4)]; parapet(b,[(-15,fy+1.0),(18,fy+1.0),(18,fy+1.6),(-15,fy+1.6)],z,1.0,'marble',3.6)
    # front pillared porch and great hall (explorable)
    hh=9.4; hw,hd=36,30; hy=2.0
    with b.at(0,hy-hd/2-7.2,z): 
        hall(b,30,10.5,hh,6,3,'marble','coral',.46); P=rect(32.4,12.9); zt=beam(b,P,hh,'marble',.45); b.cap(rect(33,13.4),hh+.02,'marble',False); chajja(b,P,zt+.1,1.7,.8,'marble'); b.cap(rect(33,13.4),zt+.2,'marble'); parapet(b,P,zt+.2,1.1,'marble',3)
        with b.at(0,-1,zt+.2): 
            z2=storey(b,rect(12,7),0,4.2,'marble','crystal',2.6,'gold',eave=1.2,par=False)
            with b.at(z=z2+.1): shala(b,12.6,7.2,4.4,'gold',5)
        for sx in(-1,1):
            with b.at(sx*13,-3.4,zt+.2): chhatri(b,1.9,3.6,8,'marble','coral')
    with b.at(0,hy,z):
        b.cap(rect(hw,hd),.03,'emerald'); b.cap(rect(34,13,0,-hd/2-7.2),.03,'emerald')
        hall(b,26,20,hh,6,4,'marble','coral',.46,arches=True)
        for x0,y0,w,rot in((-hw/2,0,hd,PI/2),(hw/2,0,hd,-PI/2),(0,hd/2,hw,0)):
            with b.at(x0,y0,0,rot): 
                Pw=[(-w/2,0),(w/2,0)]; b.sweep(Pw,[(.10,0,.10,.9,'marble_trim','scroll'),(.10,.9,.12,1.05,G),(.02,1.05,.02,6.6,'sapphire'),(.02,6.6,.12,6.7,G),(.12,6.7,.12,7.7,'marble_trim','niche'),(.12,7.7,.3,8.6,'marble_trim','gavaksha'),(.3,8.6,.5,hh,'marble_trim','lotus')],False)
                for i in range(5):
                    with b.at((i-2)*w/5,-.05,1.3): b.box(0,0,0,1.8,.14,4.0,'glow_jali'); b.box(0,-.05,0,1.78,.10,4.0,'jali'); cusp_arch(b,1.8,3.0,.95,4.6,.3,'marble',5)
        # front wall with three doors, inner and outer
        for sx in(-1,1):
            b.box(sx*14.6,-hd/2,0,6.8,.9,hh,'marble',strip=None); b.sweep(rect(6.84,.94,sx*14.6,-hd/2),[(0,1.05,0,5.6,'sapphire'),(0,5.6,.05,5.8,G),(0,6,0,7.6,'marble_trim','niche')])
        for x in(-7.6,0,7.6):
            with b.at(x,-hd/2,0): cusp_arch(b,6.2,5.2,2.6,hh,.9,'marble',9)
        for x in(-11.4,-3.8,3.8,11.4):
            with b.at(x,-hd/2,0): pillar(b,hh,.5,'marble','coral',rich=2)
        b.cap(rect(hw,hd),hh+.02,'marble',False)
        b.cap(ngon(24,7.0),hh-.03,'ceiling',False,uvfit=True)
        for x in(-13.5,13.5): b.cap(ngon(24,3.4),hh-.03,'ceiling',False,uvfit=True) if 0 else None
        for sx in(-1,1):
            for y in(-10,0,10): b.cap([(sx*13.5+px,y+py) for px,py in ngon(24,3.0)],hh-.03,'ceiling',False,uvfit=True)
        for x in(-6,6):
            for y in(-3.2,3.2,-11.5,11.5):
                with b.at(x,y,0): _hanging_lamp(b,hh,4.6)
        with b.at(0,9.6,0):
            b.box(0,.4,0,9.4,7.0,.34,'marble'); b.sweep(rect(9.44,7.04,0,.4),[(0,.03,0,.31,'gold_trim','hamsa')]); b.box(0,.6,.34,8.2,6.0,.30,'marble'); b.sweep(rect(8.24,6.04,0,.6),[(0,.36,0,.62,'gold_trim','lotus')]); b.cap(rect(8.0,5.8,0,.6),.65,'emerald',tile=3)
            with b.at(0,.9,.64): _canopy(b,6.4,4.6,5.2)
    # wings and upper storeys
    zz=z+hh+1.0
    for sx in(-1,1):
        with b.at(sx*32,2.0,0):
            W=ratha(28,34,2,.04); q=z
            for i,(h,k) in enumerate(((hh+1.0-4.6,1),(4.6,1),(6.0,.88),(5.2,.72))): q=storey(b,scale(W,k),q,h,'marble',win=3.7,eave=1.3 if i else .5,par=i>0,frieze=('niche','scroll','niche','swag')[i],base=i!=1)
            for x in(-7,0,7):
                with b.at(x,-17.5,z+6.4): jharokha(b,4.0,3.9,1.7)
            for x in(-5,5):
                with b.at(x,-15.6,z+hh+2.2): jharokha(b,3.4,3.5,1.5)
            with b.at(sx*14.4,0,z+6.4,sx*PI/2): jharokha(b,4,3.9,1.7)
            with b.at(z=q): 
                z2=storey(b,ngon(16,6.2),0,5.0,'marble','crystal',2.5,'gold',eave=1.3)
                with b.at(z=z2+.1): lotus_dome(b,6.0,6.8,'gold',40)
            for x in(-1,1):
                for y in(-1,1):
                    with b.at(x*11.6,y*14.0,z+hh+1.0): _tower(b,2.3,0,5.4,3.8,'marble','crystal')
                    with b.at(x*9.0,y*10.6,q-5.2): chhatri(b,1.8,3.4,8,'marble','coral',dome='jewelroof')
    with b.at(0,hy,0):
        q=zz; Pm=rect(37,31); b.sweep(Pm,[(0,z+hh-.1,0,zz,'marble_trim','lotus')]); b.cap(rect(38,32),zz,'marble')
        for i,(h,w,d) in enumerate(((6.4,35,27),(6.0,29,22),(6.2,23,17.5),(5.8,17.5,13.5))): q=storey(b,ratha(w,d,2,.04),q,h,'marble','crystal' if i>1 else None,3.7,'gold' if i>1 else 'crystal',eave=1.5,frieze=('niche','gavaksha','scroll','swag')[i])
        for x in(-10,-5,5,10):
            with b.at(x,-13.3,zz+.9): jharokha(b,3.6,3.9,1.6)
        with b.at(0,-13.8,zz+.9): jharokha(b,5.6,4.4,2.2)
        with b.at(0,-10.8,zz+7.2): jharokha(b,4.6,3.9,1.8)
        with b.at(z=q+.1): shala(b,17.5,12,7.0,'gold',7)
        with b.at(z=q+6.6):
            z3=storey(b,ngon(8,3.4),0,4.0,'marble','crystal',2.4,'gold',eave=1.0,par=False)
            with b.at(z=z3+.1): lotus_dome(b,3.4,4.4,'gold',24)
        with b.at(0,-9.4,zz+13.4): jharokha(b,4.2,4.0,1.8,'marble')
        for sx in(-1,1):
            for sy in(-1,1):
                with b.at(sx*15.2,sy*11.2,zz+6.6): chhatri(b,2.1,3.8,8,'marble','coral')
                with b.at(sx*12.0,sy*8.4,zz+12.6): chhatri(b,1.8,3.5,8,'marble','coral',dome='jewelroof')
@asset((1,.32,.12),ao_dist=9)
def palace_satyabhama(b):
    """rose-stone courtyard palace enclosing the parijata garden (SB 10.59.38-40)"""
    z=0; m='rose'
    B=[(-44,-34),(-16,-34),(-16,-14),(16,-14),(16,-34),(44,-34),(44,34),(-44,34)]; z=tier_mould(b,B,0,m,1.2); b.cap(B,z,'paving')
    with b.at(0,-14-.8-13*.42,0): stairs(b,22,13,z/13,.42,m)
    hh=7.2
    for sx in(-1,1):
        with b.at(sx*30,0,0):     # long side wings
            W=rect(24,60); q=z
            q=storey(b,W,q,hh,m,win=3.7,eave=1.3); q=storey(b,scale(W,.90,.95),q,5.6,m,win=3.6,eave=1.2,frieze='scroll')
            for y in(-20,-10,0,10,20):
                with b.at(-sx*12,y,z+hh+.9,-sx*PI/2): jharokha(b,3.6,3.6,1.6,'marble')
            for x in(-6,0,6):
                with b.at(x,-30,z+hh+.9): jharokha(b,3.2,3.5,1.5,'marble')
            with b.at(0,-30.1,z): door(b,3.2,4.4,'marble')
            with b.at(0,-19,q): _tower(b,5.0,0,4.6,4.6,'marble','crystal','gold',12)
            with b.at(0,19,q): _tower(b,5.0,0,4.6,4.6,'marble','crystal','gold',12)
            with b.at(0,0,q): 
                z2=storey(b,rect(9,16),0,4.0,'marble','crystal',2.6,'gold',eave=1.1)
                with b.at(0,0,z2+.1,PI/2): shala(b,16,8.4,4.6,'jewelroof',5)
            for x in(-1,1):
                for y in(-27,-10,10,27):
                    with b.at(x*9.6,y,q): chhatri(b,1.5,3.1,8,'marble','coral')
            with b.at(-sx*14.2,0,z): 
                hall(b,.02,56,5.6,1,11,'marble','coral',.32,arches=False)
                for i in range(10):
                    with b.at(0,-28+5.6*(i+.5),0,PI/2): cusp_arch(b,4.9,3.9,1.2,5.6,.3,'marble',7)
                P=rect(3.2,58); b.cap(P,5.62,'marble',False); zt=beam(b,P,5.6,'marble',.25); chajja(b,P,zt,1.1,.5,'marble'); b.cap(rect(3.6,58.4),zt+.05,'marble')
    with b.at(0,19,0):     # rear pavilion hall, open to the court
        w,d,h=32,24,8.6
        with b.at(z=z):
            b.cap(rect(w,d),.03,'emerald'); hall(b,28,20,h,6,5,'marble','coral',.42,skip=lambda i,j:0<i<5 and 0<j<4 and not(i in(1,4) and j in(1,3)))
            b.sweep([(-w/2,d/2),(w/2,d/2)],[(.1,0,.1,.9,'marble_trim','scroll'),(.02,.9,.02,6.2,'sapphire'),(.02,6.2,.15,6.4,G),(.12,6.4,.12,7.4,'marble_trim','niche'),(.12,7.4,.4,h,'marble_trim','gavaksha')],False)
            for i in range(5):
                with b.at((i-2)*5.8,d/2-.05,1.2): b.box(0,0,0,1.8,.14,3.8,'glow_jali'); b.box(0,-.05,0,1.78,.10,3.8,'jali'); cusp_arch(b,1.8,2.8,.95,4.4,.3,'marble',5)
            b.cap(rect(w,d),h+.02,'marble',False); b.cap(ngon(24,6.0),h-.03,'ceiling',False,uvfit=True)
            for x in(-9,9):
                for y in(-5,5):
                    with b.at(x,y,0): _hanging_lamp(b,h,4.2)
            with b.at(0,6.6,0): b.box(0,.4,0,9,6.4,.34,'marble'); b.sweep(rect(9.04,6.44,0,.4),[(0,.03,0,.31,'gold_trim','lotus')])
            with b.at(0,7.0,.34): _canopy(b,5.8,4.2,4.8,'cloth_green')
            P=rect(w+1,d+1); zt=beam(b,P,h,'marble',.4); chajja(b,P,zt+.1,1.8,.8,'marble'); b.cap(rect(w+2,d+2),zt+.2,'marble'); parapet(b,P,zt+.2,1.1,'marble',3)
        q=z+h+1.2; q=storey(b,ratha(25,17,2,.04),q,6.0,m,win=3.5,eave=1.3); q=storey(b,ratha(18,12,2,.04),q,5.2,'marble','crystal',3,'gold',eave=1.3)
        with b.at(z=q): lotus_dome(b,7.0,7.6,'gold',40)
        for x in(-8,0,8):
            with b.at(x,-8.8,z+h+2.2): jharokha(b,4.2,3.9,1.7,'marble')
        for sx in(-1,1):
            for sy in(-1,1):
                with b.at(sx*13.8,sy*9.8,z+h+1.4): chhatri(b,2.0,3.8,8,'marble','coral')
                with b.at(sx*9.8,sy*5.8,z+h+7.2): chhatri(b,1.6,3.3,8,'marble','coral',dome='jewelroof')
@asset((1,.32,.12),ao_dist=9)
def palace_jambavati(b):
    """green-stone sarvatobhadra (four-porched) palace with stepped bell roofs"""
    m='green'; B=ratha(58,58,2,.05); z=tier_mould(b,B,0,m,1.3); b.cap(B,z,'paving'); h=8.0
    for a in range(4):
        with b.at(0,0,0,a*PI/2):
            b.box(0,-31.2,0,12.6,3.4,z,m); b.cap(rect(12.6,3.4),z+.005,'paving') if False else None
            with b.at(0,-(29+1.45)-2.4-14*.42,0): stairs(b,12,14,z/14,.42,m)
            with b.at(0,-19.5,z): 
                hall(b,14,9,6.4,4,3,'marble','coral',.36); P=rect(16,11); zt=beam(b,P,6.4,'marble',.35); b.cap(rect(16.4,11.4),6.42,'marble',False); chajja(b,P,zt+.1,1.4,.6,'marble'); b.cap(rect(17,12),zt+.2,'marble')
                with b.at(z=zt+.2): samvarana(b,15.4,6.4,6,m,10.4)
    W=rect(26,26)
    with b.at(z=z):
        b.cap(W,.03,'emerald'); hall(b,17,17,h,4,4,'marble','coral',.42)
        for a in range(4):
            with b.at(0,0,0,a*PI/2):
                for sx in(-1,1): 
                    b.box(sx*9,-13,0,8,.8,h,m); b.sweep(rect(8.04,.84,sx*9,-13),[(0,1,0,5.0,'sapphire'),(0,5.0,.05,5.2,G),(0,5.4,0,6.9,'marble_trim','niche')])
                with b.at(0,-13,0): cusp_arch(b,9.6,5.0,2.4,h,.8,'marble',11)
        b.cap(W,h+.02,'marble',False); b.cap(ngon(24,8.0),h-.03,'ceiling',False,uvfit=True)
        for x in(-4,4):
            for y in(-4,4):
                with b.at(x,y,0): _hanging_lamp(b,h,4.4)
        with b.at(0,0,0): b.lathe([(4.2,0),(4.2,.32),(4.0,.36)],'gold_trim',48,strip='hamsa'); b.cap(ngon(48,4.1),.36,'emerald',tile=3)
        with b.at(0,0,.36): _canopy(b,5.0,5.0,4.6,'cloth_saffron')
    P=rect(27,27); q=z+h; q=storey(b,P,q,6.0,m,win=3.6,eave=1.5,frieze='gavaksha'); q=storey(b,rect(20,20),q,5.0,'marble','crystal',3.2,'gold',eave=1.4)
    with b.at(z=q+.1): samvarana(b,20,13,9,m)
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*21.5,sy*21.5,z): 
                b.sweep(rect(8,8),[(0,0,0,4.6,m),(0,4.6,.1,4.7,G),(.1,4.7,.1,5.6,m+'_trim','swag'),(.1,5.6,.3,6.0,m+'_trim','lotus')]); b.cap(rect(8.6,8.6),6.0,m)
                with b.at(z=6.0): chhatri(b,3.2,4.6,8,'marble','coral',roof='samvarana')
            with b.at(sx*11.4,sy*11.4,z+h+6.0): chhatri(b,1.8,3.4,8,'marble','coral',roof='samvarana')
# ============================================================ Sudharma
@asset((1,.32,.12),ao_dist=10,maxlen=2.8)
def sudharma(b):
    """the assembly hall given by Indra (SB 10.50.54; 10.70.17-18). Round plan, throne to the north, tiers of seats"""
    n=32; z=0; R=40
    P=ngon(n,R); z=tier_mould(b,P,0,'marble',1.5); b.cap(P,z,'paving')
    for a in range(4):
        with b.at(0,0,0,a*PI/2):
            with b.at(0,-(R*math.cos(PI/n))-.93-16*.44,0): stairs(b,14,16,z/16,.44,'marble')
    with b.at(z=z):
        b.lathe([(0,.04),(33.5,.04)][::-1],'emerald',64,tile=6) if 0 else b.cap(ngon(64,33.6),.04,'emerald')
        # outer colonnade
        ro,ho=33,8.4; k=32
        for i in range(k):
            a=-PI/2+(i+.5)*2*PI/k; 
            with b.at(ro*math.cos(a),ro*math.sin(a),0,a+PI/2): pillar(b,ho,.44,'marble','coral',rich=2)
        for i in range(k):
            a=-PI/2+i*2*PI/k; rr=ro*math.cos(PI/k); w=2*ro*math.sin(PI/k)-1.0
            with b.at(rr*math.cos(a),rr*math.sin(a),0,a+PI/2): cusp_arch(b,w,ho-2.4,1.8,ho,.35,'marble',7)
        Po=ngon(k,ro); zt=beam(b,Po,ho,'marble',.4); chajja(b,Po,zt+.1,2.2,1.0,'marble')
        ri,hi=20.5,15.0; kk=16
        # aisle roof rising to the clerestory: stepped jewel roof outside, painted ring inside
        b.lathe([(ro+.2,zt+.25),(ro-3,zt+1.3),(ro-6,zt+2.0),(ri+1.2,zt+2.7)],'jewelroof',64); b.lathe([(ri+.6,ho+.3),(ro+.1,ho+.02)],'marble',64)
        parapet(b,Po,zt+.12,1.1,'marble',3.4)
        for i in range(k//2):
            a=-PI/2+(i+.5)*2*PI/(k//2); 
            with b.at((ro-1.6)*math.cos(a),(ro-1.6)*math.sin(a),zt+.6): chhatri(b,1.7,3.6,8,'marble','coral',rail=False,dome='gold')
        # inner giant order
        for i in range(kk):
            a=-PI/2+(i+.5)*2*PI/kk
            with b.at(ri*math.cos(a),ri*math.sin(a),0,a+PI/2): pillar(b,hi,.80,'marble','coral',rich=2)
        for i in range(kk):
            a=-PI/2+i*2*PI/kk; rr=ri*math.cos(PI/kk); w=2*ri*math.sin(PI/kk)-1.8
            with b.at(rr*math.cos(a),rr*math.sin(a),0,a+PI/2): cusp_arch(b,w,hi-4.6,3.2,hi,.5,'marble',11); 
        Pi=ngon(kk,ri); zi=beam(b,Pi,hi,'marble',.6); 
        b.sweep(Pi[::-1],[(.5,hi,.5,hi+.9,'gold_trim','gavaksha')])
        # crystal clerestory drum
        zc=zi+4.4; Pd=ngon(32,ri-.3); b.sweep(Pd,[(0,zi,0,zi+.4,'marble_trim','lotus'),(-.1,zi+.4,-.1,zc-.5,'crystal'),(0,zc-.5,.1,zc,'gold_trim','ratna')])
        b.sweep(Pd[::-1],[(.35,zi,.35,zi+.4,'gold_trim','lotus'),(.30,zi+.4,.30,zc-.5,'glow_crystal'),(.35,zc-.5,.45,zc,'gold_trim','ratna')])
        for i in range(32):
            a=-PI/2+(i+.5)*2*PI/32
            with b.at((ri-.4)*math.cos(a),(ri-.4)*math.sin(a),zi,a+PI/2): b.lathe([(.24,0),(.26,.3),(.16,.45),(.15,3.6),(.26,3.9),(.28,4.4)],G,12)
        chajja(b,Pd,zc+.3,2.0,.9,'marble')
        # inner lotus dome: corbelled rings, petals and the mandala oculus
        zd=zc; Rr=ri-.4; rings=9 if b.Q>.7 else 5; dh=9.5
        for i in range(rings):
            t0,t1=i/rings,(i+1)/rings; r0,r1=Rr*math.cos(t0*1.28),Rr*math.cos(t1*1.28); h0,h1=dh*math.sin(t0*1.28)/math.sin(1.28),dh*math.sin(t1*1.28)/math.sin(1.28)
            st=('scroll','hamsa','ratna','gavaksha','lotus','swag','scroll','lotus','ratna')[i%9]; Pn=ngon(64,1)[::-1]; Rm=lambda r:[(x*r,y*r) for x,y in Pn]
            hm=h0+(h1-h0)*.72; b.sweep(Rm(r0),[(0,zd+h0,0+ (r0-r1)*.12,zd+hm,('gold' if i%2 else 'marble')+'_trim',st),((r0-r1)*.12,zd+hm,(r0-r1),zd+h1,'coral' if i%3==1 else ('sapphire' if i%3==2 else 'marble'))])
            if b.Q>.7:
                kp=max(12,int(r1*3.0))
                for j in range(kp):
                    a=(j+.5*(i%2))*2*PI/kp; 
                    with b.at(r1*math.cos(a),r1*math.sin(a),zd+h1): b.lathe([(0,-.62),(.07,-.5),(.16,-.30),(.13,-.12),(.20,0)],G,8)
        r1=Rr*math.cos(1.28); b.cap(ngon(64,r1+.05),zd+dh+.01,'ceiling',False,uvfit=True)
        with b.at(0,0,zd+dh): 
            for (rr,L,H,kn) in((3.6,1.0,-1.0,20),(2.4,.9,-1.5,16),(1.3,.7,-2.0,12)): petals(b,rr*.6,-.05,kn,L,H,G)
            b.lathe([(0,-2.9),(.16,-2.6),(.5,-2.1),(.42,-1.5),(.8,-.9),(.6,-.3),(1.0,0)],G,24); 
        # outer golden dome with crystal belt
        with b.at(0,0,zc+.5): 
            b.lathe([(ri+.4,0),(ri+.5,.5),(ri-.3,1.1)],'gold_trim',96,strip='lotus'); lotus_dome(b,ri-.2,15.5,'gold',64)
        for i in range(16):
            a=-PI/2+(i+.5)*2*PI/16
            with b.at((ri+.9)*math.cos(a),(ri+.9)*math.sin(a),zi-.2): chhatri(b,1.35,3.0,6,'marble','coral',rail=False)
        # throne dais and seats
        with b.at(0,12.5,0):
            for i,(r,h) in enumerate(((6.4,.36),(5.2,.36),(4.0,.36))): 
                with b.at(z=i*.36): b.lathe([(r,.02),(r,.34)],'gold_trim',64,strip=('hamsa','lotus','ratna')[i]); b.cap(ngon(48,r+.02),.36,'marble' if i<2 else 'emerald',tile=3)
            with b.at(0,.2,1.08): _canopy(b,5.0,4.2,5.6,'cloth_crimson')
        for r,cnt,c in((13.2,26,'cloth_crimson'),(15.6,30,'cloth_saffron'),(18.0,34,'cloth_green')):
            for i in range(cnt):
                a=PI/2+.62+(2*PI-1.24)*(i+.5)/cnt; ang=a+PI/2
                if abs(((a+PI/2+PI)%(2*PI))-PI)<.20: continue
                with b.at(r*math.cos(a),r*math.sin(a),0,ang+PI):
                    b.box(0,0,.0,1.5,1.15,.30,'ivory'); b.sweep(rect(1.52,1.17),[(0,.03,0,.27,'gold_trim','lotus')]) if b.Q>.7 else None; b.box(0,0,.30,1.36,1.02,.13,c); 
                    b.push(Matrix.Translation((0,.46,.58))@Matrix.Rotation(PI/2,4,'Y')); b.lathe([(0,-.62),(.15,-.58),(.17,0),(.15,.58),(0,.62)],c,10); b.pop()
        for i in range(8):
            a=PI/8+i*PI/4
            with b.at(9.0*math.cos(a),9.0*math.sin(a),0): _hanging_lamp(b,zd+6.5,5.6)
        for i in range(16):
            a=-PI/2+i*2*PI/16
            with b.at(27*math.cos(a),27*math.sin(a),0): _hanging_lamp(b,ho+.1,4.4)
# ============================================================ temple and service buildings
@asset((1,.32,.12),ao_dist=7)
def mandir(b):
    """city temple in Nagara idiom (temples: SB 10.69.6)"""
    b.box(0,4,0,34,58,1.6,'stone'); b.sweep(rect(34.1,58.1,0,4),[(0,.1,0,1.5,'stone_trim','gaja')]); b.cap(rect(34,58,0,4),1.62,'paving')
    with b.at(0,-25-8*.4,0): stairs(b,9,8,.2,.4,'stone')
    with b.at(0,16,1.6):
        P=ratha(15,15,3,.05); z=tier_mould(b,P,0,'stone',1.2); b.sweep(P,[(0,z,0,z+2.6,'stone_trim','niche'),(0,z+2.6,.15,z+2.8,G),(.1,z+2.8,.1,z+3.9,'stone_trim','swag'),(.1,z+3.9,0,z+4.1,'stone'),(0,z+4.1,0,z+6.6,'stone_trim','niche'),(0,z+6.6,.5,z+7.3,'stone_trim','lotus'),(.5,z+7.3,.5,z+7.5,G),(.5,z+7.5,0,z+7.8,'stone')]); zt=z+7.8; b.cap(P,zt,'stone')
        with b.at(z=zt): shikhara(b,14.6,25,'stone',16,2)
    with b.at(0,0,1.6):
        P=ratha(17,15,2,.05); z=tier_mould(b,P,0,'stone',1.2); b.cap(P,z,'emerald'); hall(b,15.6,13.6,6.4,5,5,'stone','marble',.42,skip=lambda i,j:i==2 and 0<j<4)
        with b.at(z=z): 
            Pb=rect(17,15); zt=beam(b,Pb,6.4,'stone',.4); b.cap(rect(17.6,15.6),6.42,'stone',False); b.cap(ngon(24,4.6),6.38,'ceiling',False,uvfit=True); chajja(b,Pb,zt+.1,1.6,.7,'stone'); b.cap(rect(17.8,15.8),zt+.2,'stone')
            with b.at(z=zt+.2): samvarana(b,16.6,9.6,8,'stone',14.6)
            for sx in(-1,1): 
                with b.at(sx*8.3,0,.02,PI/2): b.box(0,0,0,12,.3,1.1,'stone_trim' if 0 else 'jali','stone')
            with b.at(0,8.1,0): door(b,3.0,4.6,'marble'); b.box(0,.3,0,3.0,.1,4.6,'glow_jali')
        with b.at(0,-7.9-.6-15*.4,0): stairs(b,6,15,z/15,.4,'stone')
    with b.at(0,-20,1.6):
        b.lathe([(1.3,0),(1.3,.5),(.9,.8),(.5,1.0),(.42,8.0)],'gold',20); 
        with b.at(z=8): amalaka(b,.9,.5); 
        with b.at(z=8.5): kalasha(b,1.6)
@asset((1,.32,.12),ao_dist=5)
def stable(b):
    """stables of silver and brass (SB 10.50.52)"""
    b.box(0,0,0,30,11,.5,'stone')
    with b.at(z=.5):
        hall(b,28,9,4.6,8,3,'silver','silver',.28,arches=True); P=rect(29,10); zt=beam(b,P,4.6,'silver',.3); b.cap(P,4.62,'silver',False); chajja(b,P,zt+.1,1.4,.6,'stone')
        b.box(0,4.8,0,29,.4,4.6,'stone')
        for i in range(8): b.box(-14+i*4,2.4,0,.18,4.4,1.7,'wood_dark')
        b.box(0,4.1,.0,27,.8,.9,'stone')
        with b.at(z=zt+.1): shala(b,28.5,10,3.8,'jewelroof',7)
@asset((1,.32,.12),ao_dist=5)
def treasury(b):
    """treasury / storehouse (SB 10.50.52)"""
    P=ratha(20,16,2,.05); z=tier_mould(b,P,0,'stone',1.2); z0=z; z=storey(b,P,z,5.6,'stone',win=4.4,glass='gold',eave=1.2); z=storey(b,scale(P,.8),z,4.4,'silver',win=3.6,glass='gold',eave=1.1)
    with b.at(0,-8.5-.7-13*.36,0): stairs(b,4,13,z0/13,.36,'stone')
    with b.at(0,-8.5,z0): door(b,2.6,3.8,'marble')
    with b.at(z=z): samvarana(b,12.8,6.6,6,'gold',10.2)
    for sx in(-1,1):
        for sy in(-1,1):
            with b.at(sx*8.6,sy*6.6,z-4.4): chhatri(b,1.3,2.8,6,'marble','silver',rail=False)
@asset((1,.4),ao_dist=4)
def market(b):
    """arcade of six shops with goods"""
    r=np.random.default_rng(3); b.box(0,0,0,26,7,.55,'stone'); b.sweep(rect(26.04,7.04),[(0,.05,0,.5,'stone_trim','ratna')])
    with b.at(z=.55):
        hall(b,24,5.2,4.0,7,2,'stone','marble',.24); b.box(0,2.9,0,25,.5,4.0,'stone')
        for i in range(7): b.box(-12+i*4,1.3,0,.25,3.0,3.2,'stone')
        P=rect(25,6.4); zt=beam(b,P,4.0,'stone',.25); b.cap(P,4.02,'stone',False); chajja(b,P,zt+.1,1.3,.55,'stone'); b.cap(rect(25.6,7),zt+.2,'stone'); parapet(b,P,zt+.2,.9,'stone',4)
        for i in range(3):
            with b.at(-8+i*8,0,zt+.2): chhatri(b,1.3,2.6,6,'marble','coral',rail=False,dome='gold')
        for i in range(6):
            x=-10+i*4; c=('cloth_crimson','cloth_saffron','cloth_green','cloth_blue','cloth_white','cloth_gold')[i]
            b.box(x,-.8,0,3.0,1.6,.55,'wood_dark'); b.box(x,-.8,.55,3.1,1.7,.05,c)
            k=[(math.cos(t),math.sin(t)) for t in np.linspace(0,PI,2)]
            P0=np.array([[(x-1.8+3.6*u,-2.75-1.7*v,3.35-.75*v-.18*math.sin(PI*v)) for u in np.linspace(0,1,7)] for v in np.linspace(0,1,5)]); b.grid(P0[::-1],P0[::-1][...,:2]/1.4,c,True); b.grid((P0-np.array([0,0,.03])),P0[...,:2]/1.4,c,True)
            for sx in(-1,1): b.tube([(x+sx*1.75,-4.45,-.55),(x+sx*1.75,-4.45,2.6)],.04,'wood_dark',6)
            for j in range(12):
                xx,yy=x+r.uniform(-1.2,1.2),-.8+r.uniform(-.55,.55); mm=[('spice_yellow','spice_red','spice_green'),('petal_garland','petal_pink','cloth_white'),(G,'silver_plain',G),('cloth_crimson','cloth_blue','cloth_saffron'),('ivory','pearl','wood_gourd'),('spice_green','spice_yellow','petal_garland')][i][j%3]
                with b.at(xx,yy,.6):
                    if i in(0,5): b.lathe([(.20,0),(.24,.10),(.22,.12)],G,12); b.lathe([(.21,.10),(.12,.24),(0,.34)],mm,12)
                    elif i==1: b.lathe([(.17,0),(.25,.16),(.23,.18)],'wood_gourd',12); b.lathe([(.23,.17),(.15,.28),(0,.33)],mm,12,6,.2)
                    elif i==3: b.box(0,0,0,.55,.35,.10+.05*(j%4),mm)
                    else: b.lathe([(.09,0),(.17,.12),(.18,.22),(.08,.34),(.07,.40),(.12,.44)],mm,12)
@asset((1,.4),ao_dist=4)
def garden_pavilion(b):
    b.lathe([(6.2,0),(6.2,.5),(5.9,.6)],'marble_trim',48,strip='hamsa'); b.cap(ngon(48,5.95),.6,'emerald')
    for a in range(4):
        with b.at(0,0,0,a*PI/2):
            with b.at(0,-6.2-3*.36,0): stairs(b,2.4,3,.2,.36,'marble',False)
    with b.at(z=.45): chhatri(b,4.6,5.4,8,'marble','coral',rail=False,pr=.27)
    b.lathe([(1.0,.6),(1.05,1.0),(.9,1.1),(0,1.12)],'marble',24)
@asset((1,.4),ao_dist=3)
def fountain(b):
    """lotus fountain basin"""
    b.lathe([(5.2,0),(5.2,.62),(4.9,.72),(4.7,.70)],'marble_trim',64,strip='lotus'); b.lathe([(4.9,.72),(4.6,.70),(4.6,.05),(0,.05)],'marble',48); b.lathe([(0,.52),(4.62,.52)][::-1],'water_still',48)
    b.lathe([(1.2,.1),(1.0,.4),(.42,.7),(.36,1.5),(.6,1.75)],'marble',24)
    with b.at(z=1.7): petals(b,.4,0,14,1.3,.45,'marble'); b.lathe([(.5,.0),(1.4,.36),(1.5,.40),(1.4,.34),(0,.22)],'marble',32); b.lathe([(0,.33),(1.36,.33)][::-1],'water_still',32)
    b.lathe([(.3,1.9),(.2,2.3),(.18,2.8),(.3,2.95)],'marble',16)
    with b.at(z=2.9): petals(b,.18,0,10,.62,.30,G); b.lathe([(.2,0),(.66,.22),(.6,.2),(0,.12)],G,24)
    with b.at(z=3.1): b.lathe([(.12,0),(.16,.12),(.05,.3),(0,.42)],G,12)
@asset((1,.4),ao_dist=2)
def lamp_pillar(b):
    """dipa-stambha"""
    b.box(0,0,0,1.1,1.1,.35,'stone'); 
    with b.at(z=.35): pillar(b,3.0,.20,'stone','marble',cap=False)
    with b.at(z=3.35):
        b.lathe([(.2,0),(.45,.10),(.50,.2),(.38,.18),(.12,.12)],G,16)
        for i in range(8 if b.Q>.7 else 4):
            with b.at(.42*math.cos(i*PI/4),.42*math.sin(i*PI/4),.18): b.lathe([(.05,0),(.055,.05),(.02,.15),(0,.22)],'flame',6)
        b.lathe([(.10,.1),(.07,.9),(.24,1.0),(.27,1.08),(.10,1.04)],G,12)
        with b.at(z=1.06): b.lathe([(.09,0),(.11,.10),(.04,.30),(0,.45)],'flame',8)
@asset((1,),ao_dist=2)
def diya(b):
    b.lathe([(.05,0),(.11,.04),(.13,.09),(.10,.075),(0,.05)],'clay',12); b.lathe([(.03,.06),(.035,.10),(.012,.17),(0,.22)],'flame',6)
@asset((1,.4),ao_dist=2)
def flagpole(b):
    """banner pole: cloth itself is animated in the app"""
    b.box(0,0,0,.9,.9,.5,'stone'); b.lathe([(.16,.5),(.10,1.0),(.09,10.4)],G,10)
    for z in(3,6): b.lathe([(.10,z),(.17,z+.08),(.10,z+.2)],G,10)
    b.tube([(0,0,10.0),(1.9,0,10.0)],.04,G,6)
    with b.at(z=10.4): kalasha(b,.9)
@asset((1,.4),ao_dist=3)
def dhvaja(b):
    """Garuda-standard: tall victory pillar, crowned by a lotus and disc emblem rather than a figure"""
    b.box(0,0,0,6,6,.5,'stone'); b.box(0,0,.5,4.4,4.4,.5,'stone'); b.sweep(rect(4.42,4.42),[(0,.55,0,.95,'stone_trim','lotus')]); b.sweep(rect(3,3),[(0,1,0,2.6,'marble_trim','niche'),(0,2.6,.2,2.8,G)]); b.cap(rect(3.4,3.4),2.8,'marble')
    with b.at(z=2.8): b.lathe([(1.0,0),(1.1,.3),(.8,.6)],G,24); petals(b,.8,.3,16,.5,.5,G); b.lathe([(.74,.5),(.62,14)],'marble',24,12,.05)
    for z in(6,10,14): b.lathe([(.70,z),(.82,z+.1),(.82,z+.6),(.68,z+.7)],'gold_trim',24,strip='ratna')
    with b.at(z=16.6): 
        petals(b,.6,0,16,.9,.7,G); amalaka(b,1.1,.6); b.box(0,0,.6,1.7,1.7,.3,'marble')
        with b.at(z=.9): b.lathe([(.5,0),(.3,.3),(.25,.8)],G,16); b.push(Matrix.Translation((0,0,2.3))@Matrix.Rotation(PI/2,4,'X')); b.lathe([(1.3,-.08),(1.42,0),(1.3,.08),(1.1,.06),(1.1,-.06),(1.3,-.08)],G,48); [(b.push(Matrix.Rotation(i*PI/6,4,'Z')),b.tube([(0,0,0),(1.15,0,0)],.05,G,6),b.pop()) for i in range(12)]; b.lathe([(0,-.16),(.28,-.1),(.28,.1),(0,.16)],G,16); b.pop()
        for i in range(24):
            a=i*PI/12
            b.push(Matrix.Translation((1.42*math.cos(a),0,2.3+1.42*math.sin(a)))@Matrix.Rotation(PI/2-a,4,'Y')); b.lathe([(.08,0),(.12,.08),(0,.42)],G,6); b.pop()
@asset((1,.4),ao_dist=3,maxlen=1.2)
def chariot(b):
    """two-wheeled-pair royal ratha"""
    for sx in(-1,1):
        for y in(-.95,.95):
            b.push(Matrix.Translation((sx*1.05,y,.72))@Matrix.Rotation(PI/2,4,'Y')); b.lathe([(.60,-.05),(.72,-.05),(.72,.05),(.60,.05),(.60,-.05)],G,28,sharp=True); b.lathe([(0,-.16),(.13,-.12),(.15,0),(.13,.12),(0,.16)],G,14)
            for i in range(12): b.push(Matrix.Rotation(i*PI/6,4,'Z')); b.tube([(.1,0,0),(.62,0,0)],[.04,.028],'wood_dark' if i%2 else G,6); b.pop()
            b.pop()
    for y in(-.95,.95): b.tube([(-1.05,y,.72),(1.05,y,.72)],.06,'wood_dark',8)
    b.box(0,0,.95,1.7,3.0,.16,'wood_dark'); b.sweep(rect(1.74,3.04),[(0,.93,.08,1.2,'gold_trim','lotus')])
    b.sweep([(-.86,-1.45),(-.86,1.5),(.86,1.5),(.86,-1.45)][::-1],[(0,1.11,.05,1.85,'gold_trim','hamsa'),(.05,1.85,.05,1.92,G)],False); b.sweep([(-.86,-1.45),(-.86,1.5),(.86,1.5),(.86,-1.45)],[(.0,1.11,-.02,1.9,'cloth_crimson')],False)
    b.box(0,.9,1.11,1.5,.9,.45,'cloth_crimson')
    for sx in(-1,1):
        for y in(-.2,1.35): 
            with b.at(sx*.80,y,1.9): b.lathe([(.06,0),(.09,.1),(.045,.2),(.04,1.5),(.09,1.6)],G,10)
    b.sweep(rect(1.8,1.75,0,.57),[(.05,3.45,.10,3.62,'gold_trim','beads'),(.10,3.25,.10,3.45,'gold_trim','mango')])
    with b.at(0,.57,3.6): lotus_dome(b,1.02,.95,'gold',16)
    b.tube([(0,-1.4,1.0),(0,-2.4,.9),(0,-3.6,1.15),(0,-4.7,1.25)],.055,G,8); b.tube([(-.85,-4.5,1.3),(.85,-4.5,1.3)],.05,G,8)
    with b.at(.0,1.5,1.9): b.tube([(0,0,0),(0,.1,3.6)],.03,G,6)
@asset((1,.4),ao_dist=4,maxlen=1.5)
def boat(b):
    """high-prowed royal boat with pavilion; water line Z=0"""
    L=17; n=24; m=10; P=[];U=[]
    for i in range(n+1):
        t=i/n*2-1; y=t*L/2; w=2.1*(1-abs(t)**2.6)**.62+.02; sheer=.9+1.5*abs(t)**3.2; keel=-.75*(1-abs(t)**3)+abs(t)**5*.9
        P.append([(w*math.sin(a)*(1 if abs(a)<1.57 else 1),y,keel+(sheer-keel)*(1-math.cos(a))**.9 if abs(a)<1.571 else 0) for a in np.linspace(-PI/2,PI/2,m+1)]); U.append([(y/2,j/m*3) for j in range(m+1)])
    P=np.array(P); b.grid(P[:,::-1],np.array(U)[:,::-1],'wood_dark',True); b.grid(P*np.array([.94,.985,1])+np.array([0,0,.03]),U,'wood_dark',True)
    for k in(0,m): b.tube([tuple(p) for p in P[:,k]],.09,G,8)
    for s in(-1,1): 
        b.tube([(0,s*L/2,2.4),(0,s*(L/2+.5),3.3),(0,s*(L/2+.35),4.2),(0,s*(L/2-.2),4.6),(0,s*(L/2-.6),4.2)],[.14,.16,.15,.11,.05],G,10)
    b.box(0,.6,.45,3.4,9,.10,'wood_dark')
    with b.at(0,1.0,.55): 
        for sx in(-1,1):
            for y in(-1.8,0,1.8):
                with b.at(sx*1.35,y,0): b.lathe([(.10,0),(.12,.1),(.06,.2),(.05,2.3),(.11,2.45)],G,10)
        P=rect(3.1,4.3); b.sweep(P,[(0,2.45,.05,2.7,'gold_trim','swag'),(.02,2.2,.02,2.45,'gold_trim','mango')]); b.cap(P,2.46,'cloth_crimson',False); 
        with b.at(0,0,2.7,PI/2): shala(b,4.4,3.1,1.25,'gold',3)
        b.box(0,0,0,2.2,3.0,.35,'cloth_crimson')
    for sx in(-1,1):
        for i in range(4): y=-5.4+i*1.1; b.tube([(sx*1.2,y,1.15),(sx*3.6,y-.5,-.2)],.035,'wood_dark',6); b.push(Matrix.Translation((sx*3.75,y-.53,-.30))@Matrix.Rotation(-sx*1.0,4,'Y')); b.box(0,0,-.4,.26,.04,.7,G); b.pop()
@asset((1,.4),ao_dist=4)
def pier(b):
    """stone quay module 20 x 14 m, deck at Z=2.2 above water"""
    P=rect(20,14); b.sweep(P,[(.2,-3,.2,1.1,'stone'),(.2,1.1,.05,1.5,'stone_trim','lotus'),(.05,1.5,.05,2.05,'stone_trim','hamsa'),(.05,2.05,.12,2.2,G)]); b.cap(rect(20.2,14.2),2.2,'paving')
    for x in(-8,8): 
        with b.at(x,-6.4,2.2): b.lathe([(.30,0),(.34,.1),(.2,.3),(.18,.8),(.34,.95),(.3,1.1),(0,1.2)],G,14)
@asset((1,.4),ao_dist=3)
def balustrade(b):
    """8 m garden balustrade along X"""
    b.box(0,0,0,8,.5,.25,'marble'); b.box(0,0,.25,8,.12,.7,'jali'); b.box(0,0,.95,8,.36,.14,'marble')
    for x in(-4,0,4): 
        b.box(x,0,0,.44,.44,1.15,'marble')
        with b.at(x,0,1.15): b.lathe([(.18,0),(.22,.12),(.12,.26),(.16,.36),(0,.62)],G,12)
@asset((1,.4),ao_dist=4)
def ghat(b):
    """stepped lake edge module, 8 m along X, descending toward -Y from Z=0"""
    for i in range(6): b.box(0,-.25-.5*i+1.5,-.28*(i+1)-.6,8,.5+0*i,.28+.6,'marble'); 
    b.sweep([(-4,-3.0+1.5),(4,-3.0+1.5)],[(0,-2.4,0,-1.68,'marble')],False)
    for i in range(6): b.sweep([(-4,-.5-.5*i+1.5),(4,-.5-.5*i+1.5)],[(.01,-.28*(i+1)+.18,.01,-.28*(i+1)+.28,G)],False)
@asset((1,.4),ao_dist=4)
def bridge(b):
    """10 m causeway module along Y, 7 m wide, deck Z=0, piers to -3"""
    b.box(0,0,-.55,7,10,.55,'marble'); b.cap(rect(6.96,10),.01,'emerald',tile=4.0); b.sweep(rect(7.04,10),[(0,-.5,0,-.05,'marble_trim','lotus'),(0,-.05,.06,0,G)])
    for y in(-3.3,0,3.3):
        for x in(-2.4,2.4): 
            with b.at(x,y,-3.0): b.lathe([(.42,0),(.40,1.9),(.62,2.45)],'marble',12)
    for sx in(-1,1):
        with b.at(sx*3.3,0,0): b.box(0,0,0,.14,10,.75,'jali'); b.box(0,0,.75,.34,10,.13,'marble')
        for y in(-5,0): b.box(sx*3.3,y,0,.46,.46,1.1,'marble'); 
        for y in(-5,0):
            with b.at(sx*3.3,y,1.1): b.lathe([(.18,0),(.24,.14),(.14,.3),(.18,.4),(0,.7)],G,12)
@asset((1,),ao_dist=2)
def pots(b):
    for x,y,h,m in((0,0,1.1,'clay'),(.6,.2,.8,'clay'),(-.5,.35,.95,G),(.15,-.55,.6,'clay'),(-.55,-.35,.7,'clay')):
        with b.at(x,y,0): b.lathe([(.2*h,0),(.36*h,.16*h),(.44*h,.40*h),(.34*h,.66*h),(.16*h,.78*h),(.15*h,.86*h),(.26*h,.94*h),(.24*h,.95*h),(.1*h,.85*h)],m,20)
@asset((1,),ao_dist=2)
def purna_kumbha(b):
    """welcome pot with coconut and mango leaves (SB 1.11.15)"""
    b.box(0,0,0,.7,.7,.12,'wood_dark'); b.lathe([(.16,.12),(.30,.25),(.36,.44),(.28,.64),(.14,.72),(.13,.78),(.22,.85),(.2,.86)],G,24)
    petals(b,.12,.82,7,.26,.10,'leaf_plain'); b.lathe([(.10,.82),(.16,.92),(.14,1.04),(.05,1.14),(0,1.2)],'coconut',14)
@asset((1,.32,.12),ao_dist=6)
def lighthouse(b):
    """harbour lamp-tower (contextual, artistic)"""
    P=ngon(16,6); z=tier_mould(b,P,0,'stone',1.2); 
    for i,(h,k) in enumerate(((7,.86),(6.4,.74),(5.8,.62))): z=storey(b,scale(P,k),z,h,'stone',win=2.6,eave=.9)
    with b.at(z=z): chhatri(b,2.8,4.6,8,'marble','coral',roof='dome'); b.lathe([(.9,.4),(1.2,.8),(1.3,1.1),(.9,1.0)],G,20); b.lathe([(.7,1.0),(.8,1.5),(.35,2.6),(0,3.4)],'flame',12)
@asset((1,),ao_dist=6,maxlen=4)
def far_blocks(b):
    """8 low-cost skyline clusters for the horizon"""
    r=np.random.default_rng(12)
    b.Q=.12
    for k in range(6):
        x,y=(k%3-1)*24,(k//3-.5)*30; m=('marble','stone','rose')[k%3]; h=r.uniform(10,20); w=r.uniform(14,20); 
        b.sweep(rect(w,w*.8,x,y),[(0,0,0,h*.45,m),(0,h*.45,.3,h*.5,m+'_trim','swag'),(-1,h*.5,-1,h*.9,m),(-1,h*.9,-.6,h,G)]); b.cap(rect(w,w*.8,x,y),h*.5,m); b.cap(rect(w-1.2,w*.8-1.2,x,y),h,m)
        with b.at(x,y,h): (lotus_dome(b,w*.24,w*.28,'gold',12,True,False) if k%2 else shikhara(b,w*.42,w*.9,m,5,0))
        for sx in(-1,1):
            with b.at(x+sx*w*.36,y,h): b.lathe([(1.1,0),(1.1,2.2),(1.3,2.4),(.9,3.4),(0,5)],G,8)
# ============================================================ run
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:]; import time
    for nm in names:
        t=time.time(); f,lods,kw=A[nm]; fresh(); obs=[]
        for i,q in enumerate(lods):
            b=MB(q); f(b); k=dict(kw); ml=k.pop('maxlen',2.4)
            obs.append(build(b,f'{nm}_LOD{i}',ml if i==0 else (ml*2 if i==1 else None),samples=40 if i==0 else 24,**k))
        export(nm,obs); print(nm,round(time.time()-t,1),'s',flush=True)
