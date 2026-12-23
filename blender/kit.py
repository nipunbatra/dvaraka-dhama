"""Architectural kit for Dvārakā: a small mesh builder plus an Indian temple-architecture vocabulary.
Vocabulary is Māru-Gurjara / Nāgara inspired (artistic choice; the historical style of the scriptural city is unknown).
Blender space: Z up, fronts face -Y. Export converts to glTF Y up, fronts +Z."""
import bpy, bmesh, math, json, os, sys, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
PI=math.pi
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIM=json.load(open(f'{ROOT}/data/trim_table.json'))
TILE=dict(stone=5.0,marble=5.0,gold=1.6,emerald=6.0,sapphire=2.4,coral=2.2,jali=1.3,paving=8.0,jewelroof=2.6,crystal=2.0,silver=1.6,grass=6.0,sand=8.0,wood=2.0,cloth=1.4,rose=5.0,green=5.0,plain=2.0)

class MB:
    def __init__(s,Q=1.0): s.V=[];s.F=[];s.U=[];s.M=[];s.S=[];s.n=0;s.mats=[];s.T=[Matrix()];s.Q=Q
    def push(s,m): s.T.append(s.T[-1]@m)
    def pop(s): s.T.pop()
    def at(s,x=0,y=0,z=0,rot=0,sc=1): return _Ctx(s,Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(sc,4) if np.isscalar(sc) else Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((*sc,1)))
    def mid(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def raw(s,v,faces,uv,mat,smooth):
        """v (n,3), faces list of index tuples, uv (n,2) per vertex"""
        M=np.array(s.T[-1]); v=np.asarray(v,float); v=v@M[:3,:3].T+M[:3,3]; flip=np.linalg.det(M[:3,:3])<0
        s.V.append(v); b=s.n; k=s.mid(mat)
        for f in faces:
            f=tuple(b+i for i in f); s.F.append(f[::-1] if flip else f); s.M.append(k); s.S.append(smooth)
        s.U.append(np.asarray(uv,float)); s.n+=len(v)
    def grid(s,P,UV,mat,smooth=True):
        P=np.asarray(P,float); m,n=P.shape[:2]; f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(m-1) for j in range(n-1)]
        s.raw(P.reshape(-1,3),f,np.asarray(UV,float).reshape(-1,2),mat,smooth)
    # ---------------------------------------------------------------- lathe
    def lathe(s,prof,mat,seg=32,lobes=0,amp=0,strip=None,tile=None,sweep=2*PI,a0=0,flat=False,sharp=False):
        """prof [(r,z),...]; None in the list = hard crease. lobes: petal/rib modulation."""
        seg=max(6,int(seg*(.35+.65*s.Q))) if not flat else seg
        if lobes and s.Q>.3: seg=max(seg,lobes*(4 if s.Q>.7 else 2))
        runs=[[]]
        for p in prof:
            if p is None: runs.append([runs[-1][-1]])
            else: runs[-1].append(p)
        t=tile or TILE.get(mat.split('_')[0],2.0)
        th=a0+np.linspace(0,sweep,seg+1)
        for r in runs:
            r=np.array(r,float); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(r,axis=0).T))])
            R=np.maximum(r[:,0],0)[:,None]*np.ones(seg+1)
            if lobes: R=R*(1-amp+amp*np.abs(np.cos(lobes/2*(th-a0)))**.7)
            P=np.dstack([R*np.cos(th),R*np.sin(th),r[:,1][:,None]*np.ones(seg+1)])
            Rm=max(r[:,0].max(),.01)
            if strip:
                v0,v1,px=TRIM[strip]; h=L[-1]; rep=max(1,round(2*PI*Rm/(h*2048/px)))*sweep/(2*PI)
                U=np.dstack([np.ones((len(r),1))*np.linspace(0,rep,seg+1),(v0+(v1-v0)*L/h)[:,None]*np.ones(seg+1)])
            else:
                rep=max(1,round(2*PI*Rm/t))*sweep/(2*PI); U=np.dstack([np.ones((len(r),1))*np.linspace(0,rep,seg+1),(L/t)[:,None]*np.ones(seg+1)])
            if flat:
                for j in range(seg): s.grid(P[:,j:j+2],U[:,j:j+2],mat,False)
            else: s.grid(P,U,mat,not sharp)
    # ---------------------------------------------------------------- moulded sweeps around a plan
    def sweep(s,poly,segs,closed=True):
        """poly: CCW plan [(x,y)]. segs: [(o0,z0,o1,z1,mat,strip)] with outward offsets."""
        poly=[Vector(p[:2]) for p in poly]; n=len(poly)
        def off(o):
            out=[]
            for i in range(n):
                a,b,c=poly[i-1],poly[i],poly[(i+1)%n]; d1=(b-a).normalized(); d2=(c-b).normalized()
                n1=Vector((d1.y,-d1.x)); n2=Vector((d2.y,-d2.x))
                if not closed and i==0: out.append(b+n2*o); continue
                if not closed and i==n-1: out.append(b+n1*o); continue
                k=1+n1.dot(n2); out.append(b+(n1+n2)*(o/max(k,.25)))
            return out
        for g in segs:
            o0,z0,o1,z1,mat=g[:5]; strip=g[5] if len(g)>5 else None
            A,B=off(o0),off(o1); h=math.hypot(o1-o0,z1-z0)
            if h<1e-5: continue
            for i in range(n if closed else n-1):
                j=(i+1)%n; a0,a1,b0,b1=A[i],A[j],B[i],B[j]; L=(poly[j]-poly[i]).length
                if (a1-a0).length<1e-4 and (b1-b0).length<1e-4: continue
                d=(poly[j]-poly[i]).normalized(); mid=(poly[i]+poly[j])/2
                u=lambda q:(q-mid).dot(d)
                if strip:
                    v0,v1,px=TRIM[strip]; k=px/(h*2048); uv=[[(u(a0)*k,v0),(u(a1)*k,v0)],[(u(b0)*k,v1),(u(b1)*k,v1)]]
                else:
                    t=TILE.get(mat.split('_')[0],2.0); zz=z0 if abs(z1-z0)>1e-4 else o0
                    uv=[[(u(a0)/t,zz/t),(u(a1)/t,zz/t)],[(u(b0)/t,(zz+h)/t),(u(b1)/t,(zz+h)/t)]]
                s.grid([[(*a0,z0),(*a1,z0)],[(*b0,z1),(*b1,z1)]],uv,mat,False)
    def cap(s,poly,z,mat,up=True,hole=None,tile=None,uvfit=False):
        t=tile or TILE.get(mat.split('_')[0],2.0); loops=[[Vector((*p[:2],0)) for p in poly]]
        if hole: loops.append([Vector((*p[:2],0)) for p in hole])
        pts=[p for l in loops for p in l]; tris=tessellate_polygon(loops); v=[(p.x,p.y,z) for p in pts]; f=[]
        for a,b,c in tris:
            ccw=(pts[b]-pts[a]).cross(pts[c]-pts[a]).z>0; f.append((a,b,c) if ccw==up else (a,c,b))
        if uvfit:
            xs=[p.x for p in pts];ys=[p.y for p in pts];w=max(max(xs)-min(xs),max(ys)-min(ys));uv=[((p.x-min(xs))/w,(p.y-min(ys))/w) for p in pts]
        else: uv=[(p.x/t,p.y/t) for p in pts]
        s.raw(v,f,uv,mat,False)
    def box(s,x,y,z,w,d,h,mat,top=None,bottom=False,strip=None):
        P=rect(w,d,x,y); s.sweep(P,[(0,z,0,z+h,mat,strip)]); s.cap(P,z+h,top or mat)
        if bottom: s.cap(P,z,mat,False)
    def extrude(s,outline,y0,y1,mat,back=True,sides=None,tile=None):
        """outline in XZ plane (CCW seen from -Y), extruded y0..y1"""
        t=tile or TILE.get(mat.split('_')[0],2.0); pts=[Vector((x,z,0)) for x,z in outline]; tris=tessellate_polygon([pts])
        ff=[]
        for a,b,c in tris: ff.append((a,b,c) if (pts[b]-pts[a]).cross(pts[c]-pts[a]).z>0 else (a,c,b))
        uv=[(p.x/t,p.y/t) for p in pts]
        s.raw([(p.x,y0,p.y) for p in pts],ff,uv,mat,False)
        if back: s.raw([(p.x,y1,p.y) for p in pts],[f[::-1] for f in ff],uv,mat,False)
        n=len(pts); L=0; area=sum(pts[i].x*pts[(i+1)%n].y-pts[(i+1)%n].x*pts[i].y for i in range(n)); sg=area>0
        for i in range(n):
            a,b=pts[i],pts[(i+1)%n]; l=(b-a).length
            q=[(a.x,y0,a.y),(b.x,y0,b.y),(b.x,y1,b.y),(a.x,y1,a.y)]; u=[(L/t,0),((L+l)/t,0),((L+l)/t,(y1-y0)/t),(L/t,(y1-y0)/t)]; L+=l
            s.raw(q,[(3,2,1,0)] if sg else [(0,1,2,3)],u,sides or mat,False)
    def tube(s,pts,r,mat,seg=8,closed=False,tile=None):
        pts=[Vector(p) for p in pts]; n=len(pts); rs=r if hasattr(r,'__len__') else [r]*n; seg=max(4,int(seg*(.5+.5*s.Q))); t=tile or TILE.get(mat.split('_')[0],1.5)
        rows=[];uv=[];up=Vector((0,0,1));L=0
        for i,p in enumerate(pts):
            d=(pts[(i+1)%n]-pts[i-1]) if (closed or 0<i<n-1) else (pts[min(i+1,n-1)]-pts[max(i-1,0)]); d.normalize()
            x=d.cross(up); x=x if x.length>.05 else d.cross(Vector((0,1,0))); x.normalize(); y=x.cross(d)
            if i: L+=(p-pts[i-1]).length
            rows.append([p+(x*math.cos(a)+y*math.sin(a))*rs[i] for a in np.linspace(0,-2*PI,seg+1)]); uv.append([(k/seg,L/t) for k in range(seg+1)])
        if closed: rows.append(rows[0]); uv.append([(a,L/t+.1) for a,_ in uv[0]])
        s.grid([[tuple(q) for q in r] for r in rows],uv,mat,True)

class _Ctx:
    def __init__(c,s,m): c.s,c.m=s,m
    def __enter__(c): c.s.push(c.m)
    def __exit__(c,*a): c.s.pop()

# ==================================================================== plans
def rect(w,d,x=0,y=0): return [(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]
def ngon(n,r,a0=None): a0=-PI/2-PI/n if a0 is None else a0; return [(r*math.cos(a0+i*2*PI/n),r*math.sin(a0+i*2*PI/n)) for i in range(n)]
def ratha(w,d,steps=2,p=.06,c=.42):
    """stepped (triratha/pancaratha) plan: projecting central bays on each face"""
    q=[]
    pw,pd=w*p,d*p; o=steps
    # one quadrant corner chain, from bottom face centre to right face centre
    xs=[w/2*(c+(1-c)*i/o) for i in range(o+1)]; ys=[d/2*(c+(1-c)*i/o) for i in range(o+1)]
    m=min(pw,pd); chain=[]
    for i in range(o+1): # bottom face: going right, stepping inwards (up)
        y=-d/2-m*(o-i)+m*o*.5; 
        if i==0: chain+=[(xs[0],y)]
        else: chain+=[(xs[i-1],y),(xs[i],y)]
    for i in range(o,-1,-1): # right face going up, stepping outward
        x=w/2+m*(o-i)-m*o*.5
        if i==o: chain[-1]=(x,chain[-1][1]); chain+=[(x,-ys[i-1])] if i>0 else []
        else: chain+=[(x,-ys[i])] + ([(x,-ys[i-1])] if i>0 else [])
    clean=[]
    for a in chain:
        if not clean or math.hypot(a[0]-clean[-1][0],a[1]-clean[-1][1])>1e-6: clean.append(a)
    Q1=clean; Q2=[(x,-y) for x,y in Q1[::-1]]; Q3=[(-x,-y) for x,y in Q1]; Q4=[(-x,-y) for x,y in Q2]
    return Q1+Q2+Q3+Q4
def scale(poly,k,ky=None): return [(x*k,y*(ky or k)) for x,y in poly]

def sized(i,ref,name=None):
    """scale tessellation by the real size of an element so small parts stay cheap"""
    import functools,inspect
    def dec(f):
        sig=inspect.signature(f)
        @functools.wraps(f)
        def g(b,*a,**k):
            v=sig.bind(b,*a,**k); v.apply_defaults(); x=v.arguments[i]; q=b.Q; b.Q=q*min(1,max(.52 if q>=.95 else (.40 if q>=.75 else .28),(x/ref)))
            try: return f(b,*a,**k)
            finally: b.Q=q
        return g
    return dec
# ==================================================================== ornaments
@sized('h',2.0)
def kalasha(b,h=1.6,mat='gold'):
    """purna-kalasha finial"""
    k=h/1.6
    if b.Q<.3: b.lathe([(x*k,z*k) for x,z in [(.34,0),(.20,.18),(.46,.48),(.18,.84),(.16,1.15),(0,1.6)]],mat+'_plain',8); return
    b.lathe([(x*k,z*k) for x,z in [(.34,0),(.38,.06),(.30,.12),(.18,.17),(.22,.22),(.42,.38),(.47,.52),(.40,.68),(.22,.78),(.15,.84),(.26,.90),(.28,.94),(.13,1.0),(.17,1.08),(.16,1.18),(.07,1.36),(.025,1.52),(0,1.6)]],mat+'_plain',20)
@sized('r',.9)
def amalaka(b,r,h,mat='gold',ribs=24):
    b.lathe([(r*.62,0),(r*.86,h*.12),(r*.98,h*.34),(r,h*.5),(r*.98,h*.66),(r*.86,h*.88),(r*.62,h)],mat+'_plain',ribs*4 if b.Q>.7 else ribs,ribs if b.Q>.25 else 0,.10)
@sized('L',.35)
def petals(b,r,z,n,L,H,mat,out=1.0,curl=.35,wide=1.0):
    """ring of real lotus petals, base radius r"""
    if b.Q<.3: return
    m,k=(6,4) if b.Q>.7 else (4,2)
    for i in range(n):
        a=i*2*PI/n; w=2*PI*r/n*.62*wide; P=[];U=[]
        for t in np.linspace(0,1,m+1):
            ww=w*(math.sin(PI*(.22+.78*t**.9))**.75) if t<1 else 0.001; rr=r+out*L*(t**1.2)+0; z1=z+H*(1-(1-t)**2)-curl*L*max(0,t-.55)**2*0; row=[];ur=[]
            for q in np.linspace(-1,1,k+1): 
                cup=(q*q)*w*.30*(1-t*.5); row.append(((rr-cup)*math.cos(a)-q*ww*math.sin(a),(rr-cup)*math.sin(a)+q*ww*math.cos(a),z1)); ur.append((q*.2+.5,t*.6))
            P.append(row);U.append(ur)
        b.grid(np.array(P)[:,::-1],np.array(U)[:,::-1],mat,True); b.grid(P,U,mat,True)
@sized('r',3.2)
def lotus_dome(b,r,h,mat='gold',ribs=32,fin=True,petal=True):
    """low ribbed lotus dome with amalaka and kalasha"""
    p=[(r*1.02,0),(r*1.05,h*.05),(r*1.03,h*.10)]+[(r*math.cos(t)**.82,h*(.10+.90*math.sin(t)**1.05)) for t in np.linspace(.06,1.36,14 if b.Q>.5 else 6)]
    b.lathe(p,mat,ribs*4 if b.Q>.7 else 32,ribs if b.Q>.25 else 0,.045)
    if petal: petals(b,r*1.0,h*.02,ribs//2,r*.16,h*.24,mat+'_plain' if mat=='gold' else 'gold_plain')
    top=p[-1]; petals(b,top[0]*.9,top[1]-h*.02,12,r*.16,h*.12,'gold_plain'); 
    with b.at(z=top[1]-h*.01):
        b.lathe([(top[0]*1.02,0),(top[0]*.8,h*.05),(top[0]*.7,h*.09)],'gold_plain',20)
        with b.at(z=h*.08): amalaka(b,r*.27,h*.14)
        if fin:
            with b.at(z=h*.21): kalasha(b,h*.55)
def beam(b,poly,z,mat='marble',w=.35):
    """architrave ring: lotus, garland-swag frieze, beads"""
    b.sweep(poly,[(-w,z,w*.2,z,mat),(w*.2,z,w*.2,z+.14,mat+'_trim','beads'),(w*.2,z+.14,w*.5,z+.18,mat),(w*.5,z+.18,w*.5,z+.70,mat+'_trim','swag'),(w*.5,z+.70,w*.9,z+.92,mat+'_trim','lotus'),(w*.9,z+.92,w*.9,z+1.0,'gold_plain')]); 
    return z+1.0
def chajja(b,poly,z,out=1.2,drop=.55,mat='stone',th=.12):
    """sloping stone eave with mango-leaf fringe"""
    b.sweep(poly,[(0,z,out,z-drop,mat),(out,z-drop,out+.03,z-drop-.02,'gold_plain'),(out+.03,z-drop-.02,out+.03,z-drop+th,'gold_plain'),(out+.03,z-drop+th,0,z+th+.1,mat)])
    b.sweep(poly,[(out-.04,z-drop-.26,out-.04,z-drop,'gold_trim','mango')])
    return z+th+.1
def parapet(b,poly,z,h=1.0,mat='marble',post=2.4,fin=True,inset=.25):
    if b.Q<.36:
        b.sweep([*poly],[(-inset,z,-inset,z+h,'jali' if b.Q>.3 else mat+'_trim',None if b.Q>.3 else 'niche'),(-inset,z+h,-inset-.2,z+h,mat),(-inset-.2,z+h,-inset-.2,z,mat)]); return
    P=[(0,z,0,z+.18,mat),(0,z+.18,-.05,z+.18,mat),(-.05,z+.18,-.05,z+h-.2,'jali'),(-.05,z+h-.2,.05,z+h-.2,mat),(.05,z+h-.2,.05,z+h,mat+'_trim','beads'),(.05,z+h,-.22,z+h,mat),(-.22,z+h,-.22,z,mat)]
    b.sweep([*poly],[(o-inset,z0,o1-inset,z1,m,*r) for o,z0,o1,z1,m,*r in P])
    n=len(poly)
    for i in range(n):
        a,c=Vector(poly[i]),Vector(poly[(i+1)%n]); L=(c-a).length; k=max(1,int(L/post)); d=(c-a)/max(L,1e-6); nn=Vector((d.y,-d.x))
        if L<.9: continue
        for j in range(k if b.Q>.3 else 1):
            q=a+(c-a)*(j/k)-nn*(inset+.05); b.box(q.x,q.y,z,.34,.34,h+.12,mat)
            if fin and b.Q>.3:
                with b.at(q.x,q.y,z+h+.12): 
                    if b.Q>.95: b.lathe([(.16,0),(.19,.10),(.12,.22),(.07,.28),(.10,.34),(.03,.50),(0,.56)],'gold_plain',10)
                    else: b.lathe([(.17,0),(.12,.22),(0,.5)],'gold_plain',6)
def merlons(b,poly,z,w=1.15,h=1.45,mat='stone',t=.42):
    n=len(poly)
    prof=[(-.46,0),(.46,0),(.46,.45),(.40,.62),(.24,.78),(.10,.86),(0,1),(-.10,.86),(-.24,.78),(-.40,.62),(-.46,.45)] if b.Q>.5 else [(-.46,0),(.46,0),(.42,.55),(0,1),(-.42,.55)]
    for i in range(n):
        a,c=Vector(poly[i]),Vector(poly[(i+1)%n]); L=(c-a).length; k=int(L/w)
        if k<1: continue
        d=(c-a)/L; ang=math.atan2(d.y,d.x)
        for j in range(k):
            q=a+d*(L*(j+.5)/k)
            with b.at(q.x,q.y,z,ang): b.extrude([(x*L/k*.94,y*h) for x,y in prof],.05,.05+t,mat)

# ==================================================================== pillars, arches, stairs
@sized('r',.40)
def pillar(b,h,r=.42,mat='marble',shaft=None,cap=True,rich=1):
    """square base -> octagon -> round fluted -> pot and foliage -> ribbed cushion -> bracket capital"""
    sh=shaft or mat; g='gold_plain'; q=b.Q
    B=rect(2.5*r,2.5*r); o=0
    if q<.2:
        b.box(0,0,0,2.4*r,2.4*r,1.5*r,mat); b.lathe([(r*.95,1.5*r),(r*.85,h-.6*r)],sh,7); b.box(0,0,h-.6*r,2.6*r,2.6*r,.6*r,mat); return
    b.sweep(B,[(0,0,0,.22*r*2,mat),(0,.44*r,-.12*r,.52*r,g),(-.12*r,.52*r,-.12*r,1.25*r,mat+'_trim','ratna'),(-.12*r,1.25*r,-.02*r,1.35*r,g),(-.02*r,1.35*r,-.02*r,1.5*r,mat),(-.02*r,1.5*r,-.5*r,1.75*r,mat)])
    z0=1.6*r; H=h-(2.4*r if cap else 0); hh=H-z0
    if q<.3:
        b.lathe([(r*1.02,z0),(r*.86,H)],sh,8); 
    else:
        petals(b,r*.92,z0-.05*r,12,r*.30,r*.42,g) if q>.7 else None
        z1=z0+hh*.24; z2=z0+hh*.62; z3=z0+hh*.80
        b.lathe([(r*1.04,z0),(r*1.0,z1)],sh,8,flat=True,a0=PI/8)
        b.lathe([(r*1.02,z1),(r*1.13,z1+.05*r),(r*1.13,z1+.12*r),(r*1.0,z1+.2*r)],g,20)
        b.lathe([(r*.95,z1+.18*r),(r*.91,z2)],sh,28,14 if q>.7 else 0,.05)
        if rich and q>.5: b.lathe([(r*.985,(z1+z2)/2-.35*r),(r*.985,(z1+z2)/2+.45*r)],'gold_trim',20,strip='ratna')
        b.lathe([(r*.95,z2),(r*1.08,z2+.06*r),(r*1.08,z2+.14*r),(r*.80,z2+.24*r)],g,20)
        # pot (ghata) with overflowing leaves
        hp=z3-z2-.2*r; b.lathe([(r*.80,z2+.2*r),(r*1.10,z2+.2*r+hp*.22),(r*1.20,z2+.2*r+hp*.48),(r*1.02,z2+.2*r+hp*.80),(r*.74,z2+.2*r+hp)],sh if rich<2 else g,24,12 if q>.7 else 0,.06)
        petals(b,r*.70,z3-.06*r,8,r*.55,-r*.5,g,1.0) if q>.7 else None
        b.lathe([(r*.74,z3),(r*.72,H-.62*r)],sh,16); b.lathe([(r*.72,H-.62*r),(r*.9,H-.55*r),(r*.9,H-.5*r),(r*.7,H-.42*r)],g,16)
        with b.at(z=H-.44*r): amalaka(b,r*1.28,.62*r,'gold' if rich else 'gold',16)
    if cap:
        b.sweep(rect(2.7*r,2.7*r),[(-.25*r,H+.05*r,0,H+.25*r,mat),(0,H+.25*r,0,H+.62*r,mat+'_trim','lotus'),(0,H+.62*r,.06*r,H+.72*r,g)]); b.cap(rect(2.82*r,2.82*r),H+.72*r,mat)
        zc=H+.7*r; ht=h-zc; L=2.6*r
        if q<.3: b.box(0,0,zc,L*1.6,1.3*r,ht,mat); return
        pr=[(0,0),(L*.42,0),(L*.60,ht*.10),(L*.70,ht*.30),(L*.66,ht*.44),(L*.80,ht*.50),(L*.96,ht*.62),(L,ht*.80),(L,ht),(0,ht)]
        for k in range(4):
            with b.at(0,0,zc,k*PI/2): b.extrude(pr,-.55*r,.55*r,mat)
        if q>.7:
            for k in range(4):
                with b.at(0,0,zc,k*PI/2): b.extrude([(L*.70,ht*.26),(L*.82,ht*.02),(L*.90,-ht*.10),(L*.92,ht*.08),(L*.84,ht*.34),(L*.78,ht*.46)],-.2*r,.2*r,g)
@sized('w',3.4)
def cusp_arch(b,w,z0,rise,ztop,depth,mat='marble',cusps=7,rim='gold_plain',fill=True,amp=.09,y=0):
    """toraṇa arch between two supports: opening width w, springing z0, crown z0+rise, flat top ztop"""
    N=(cusps*8 if b.Q>.7 else cusps*4) if b.Q>.3 else 12; amp=amp if b.Q>.3 else 0; og=.10 if b.Q>.5 else 0
    def curve(k): 
        out=[]
        for t in np.linspace(0,1,N+1):
            a=PI*(1-t); c=1-amp*(1-abs(math.sin(cusps*PI*t)))*k; rr=abs(math.sin(a))**(.92 if og else .62)
            out.append((w/2*math.cos(a)*(c if 0<t<1 else 1),z0+rise*rr*c+ (rise*og*max(0,1-abs(t-.5)*7))*k))
        return out
    C=curve(1); T=[(x if abs(x)<w/2 else math.copysign(w/2,x),ztop) for x,_ in C]; t=TILE.get(mat.split('_')[0],2.)
    if fill:
        for yy,fl in((y-depth/2,1),(y+depth/2,-1)):
            P=np.array([[(x,yy,z) for x,z in C],[(x,yy,z) for x,z in T]]); U=np.array([[(x/t,z/t) for x,z in C],[(x/t,z/t) for x,z in T]])
            b.grid(P[:,::fl],U[:,::fl],mat,False)
        P=np.array([[(x,y+depth/2,z) for x,z in C],[(x,y-depth/2,z) for x,z in C]]); L=np.cumsum([0]+[math.dist(C[i],C[i+1]) for i in range(N)]); b.grid(P,[[(l/t,0) for l in L],[(l/t,depth/t) for l in L]],mat,False)
    if rim and b.Q>.3:
        for yy in((y-depth/2-.02,y+depth/2+.02) if fill else (y,)): b.tube([(x,yy,z) for x,z in C],.055 if fill else depth/2,rim,6)
def stairs(b,w,n,rise,run,mat='stone',side=True):
    """climbs toward +Y starting at y=0, z=0; top at (n*run, n*rise)"""
    if b.Q<.24:
        with b.at(0,0,0,PI/2): b.extrude([(0,0),(n*run,0),(n*run,n*rise)],-w/2,w/2,mat)
        return
    for i in range(n):
        b.box(0,(n*run+i*run)/2,i*rise,w,n*run-i*run,rise,mat)
        if b.Q>.7: b.sweep(rect(w+.02,n*run-i*run+.04,0,(n*run+i*run)/2),[(0,(i+1)*rise-.05,0,(i+1)*rise,'gold_plain')])
    if side:
        for sx in(-1,1):
            x=sx*(w/2+.45); b.extrude([(0,0)][:0]+[(-.45,0),(.45,0),(.45,n*rise*.5),(-.45,n*rise*.5)],-.6,0,mat)if 0 else None
            pts=[(0,0),(n*run,0),(n*run,n*rise+.55),(0,.75)]
            with b.at(x,0,0,PI/2): b.extrude(pts,-.4,.4,mat)
            b.box(x,-.35,0,1.0,.95,1.15,mat)
            with b.at(x,-.35,1.15): b.lathe([(.36,0),(.42,.08),(.30,.18),(.46,.42),(.40,.66),(.2,.78),(.26,.86),(0,1.1)],'gold_plain',14)
def tier_mould(b,poly,z,mat='stone',s=1.0,gaja=True):
    """adhishthana: jadya-kumbha, karnika, gaja-thara, hamsa, lotus. returns z"""
    T=mat+'_trim';S=[]
    def add(o0,z0,o1,z1,m,*r): S.append((o0*s,z+z0*s,o1*s,z+z1*s,m,*r))
    add(.62,0,.62,.30,mat);add(.62,.30,.40,.62,T,'lotus');add(.40,.62,.44,.70,'gold_plain')
    if gaja: add(.36,.70,.36,1.42,T,'gaja');add(.36,1.42,.46,1.50,'gold_plain');add(.46,1.5,.30,1.62,mat);add(.24,1.62,.24,2.08,T,'hamsa');add(.24,2.08,.40,2.20,mat);add(.40,2.20,.40,2.34,T,'beads');add(.40,2.34,0,2.5,mat);e=2.5
    else: add(.36,.70,.36,1.05,T,'ratna');add(.36,1.05,.46,1.12,'gold_plain');add(.46,1.12,0,1.3,mat);e=1.3
    b.sweep(poly,S); return z+e*s

# ==================================================================== roofs
@sized('w',11)
def samvarana(b,w,h,tiers=6,mat='stone',d=None):
    """stepped pyramidal bell roof (Gujarati mandapa roof)"""
    d=d or w; tiers=tiers if b.Q>.3 else 3
    for i in range(tiers):
        k=1-i/tiers; k2=1-(i+1)/tiers; ww,dd=max(w*k,.8),max(d*k,.8); z=h*i/tiers; hh=h/tiers; P=rect(ww,dd)
        b.sweep(P,[(0,z,.10,z+hh*.08,'gold_plain'),(.10,z+hh*.08,.10,z+hh*.42,mat+'_trim','gavaksha' if i%2==0 else 'lotus'),(.10,z+hh*.42,.22,z+hh*.5,mat),(.22,z+hh*.5,-ww*.5/tiers/k*.9 if i<tiers-1 else -ww*.3,z+hh,mat)])
        if b.Q>.3 and i<tiers-1:
            n=max(1,int((tiers-i)/ (1 if b.Q>.7 else 2)))
            for sx,sy in((1,0),(-1,0),(0,1),(0,-1)):
                for j in range(n+1):
                    u=(j/n-.5)*2; x=sx*(ww/2-.02*w) if sx else u*(ww/2-.02*w); y=sy*(dd/2-.02*w) if sy else u*(dd/2-.02*w); rr=min(w,d)*.032+.10
                    with b.at(x,y,z+hh*.55): b.lathe([(rr,0),(rr*1.1,rr*.25),(rr*.9,rr*.9),(rr*.4,rr*1.3),(rr*.5,rr*1.45),(0,rr*2.3)],'gold_plain' if j in(0,n) or j*2==n else mat,10)
    with b.at(z=h*.985):
        r=max(.6,w*.085); b.lathe([(r*.9,0),(r*.7,r*.4)],mat,16)
        with b.at(z=r*.35): amalaka(b,r*1.3,r*.8)
        with b.at(z=r*1.1): kalasha(b,r*3.0)
@sized('w',8)
def shikhara(b,w,h,mat='stone',levels=14,spires=1,gold_top=True):
    """Nagara curvilinear spire on a stepped plan, optional clustered urushringas"""
    levels=levels if b.Q>.7 else (8 if b.Q>.3 else 5); P=ratha(w,w,2,.05); prof=lambda t:(1-.60*t**1.55-.10*t)
    for i in range(levels):
        t0,t1=i/levels,(i+1)/levels; k0,k1=prof(t0),prof(t1); z0,z1=h*t0,h*t1; o0=(k0-1)*w/2; o1=(k1-1)*w/2; hh=z1-z0
        A=scale(P,k0); d=(k1-k0)*w/2
        b.sweep(A,[(0,z0,.02*w*k0,z0+hh*.10,'gold_plain' if i%3==0 else mat),(.02*w*k0,z0+hh*.10,.02*w*k0+d*.55,z0+hh*.72,mat+'_trim','gavaksha' if i%2==0 else 'scroll'),(.02*w*k0+d*.55,z0+hh*.72,.035*w*k0+d*.7,z0+hh*.80,mat),(.035*w*k0+d*.7,z0+hh*.80,d,z1,mat)])
        if b.Q>.7 and i%3==2 and i<levels-1:
            for sx in(-1,1):
                for sy in(-1,1):
                    with b.at(sx*w*k0*.44,sy*w*k0*.44,z0+hh*.5): amalaka(b,w*.055*k0+.05,hh*.42,'gold',12)
    k=prof(1); b.cap(scale(P,k),h,mat)
    with b.at(z=h):
        R=w*k*.5; b.lathe([(R*.9,0),(R*.66,R*.18),(R*.62,R*.5)],mat,24)
        with b.at(z=R*.42): amalaka(b,R*1.42,R*.78,'gold' if gold_top else mat,28)
        with b.at(z=R*1.14): b.lathe([(R*.9,0),(R*.6,R*.22),(R*.4,R*.3)],'gold_plain',20)
        with b.at(z=R*1.4): kalasha(b,R*2.4)
    if spires:
        for a in range(4):
            with b.at(math.sin(a*PI/2)*w*.36,-math.cos(a*PI/2)*w*.36,0): shikhara(b,w*.46,h*.60,mat,9,0)
        if spires>1:
            for sx in(-1,1):
                for sy in(-1,1):
                    with b.at(sx*w*.40,sy*w*.40,0): shikhara(b,w*.30,h*.42,mat,7,0)
@sized('D',7)
def shala(b,L,D,H,mat='gold',n=5,crystal=False):
    """valabhi/sala wagon-vault roof with horseshoe gables and a row of kalashas (long axis X)"""
    N=18 if b.Q>.7 else (10 if b.Q>.3 else 6); arc=[(D/2*math.cos(a)*(1+.14*math.sin(a)**2*(1 if abs(math.cos(a))>.2 else .6)),H*math.sin(a)**.80) for a in np.linspace(0,PI,N+1)]
    t=TILE.get(mat.split('_')[0],2.); m=max(2,int(L/2.0)) if b.Q>.5 else 2; xs=np.linspace(-L/2,L/2,m+1); l=np.concatenate([[0],np.cumsum([math.dist(arc[i],arc[i+1]) for i in range(N)])])
    b.grid([[(x,-y,z) for y,z in arc] for x in xs][::-1],[[(x/t,q/t) for q in l] for x in xs][::-1],mat,True)
    if b.Q>.3:
        for x in np.linspace(-L/2,L/2,max(3,int(L/3.2)+1)): b.tube([(x,-y*1.015,z*1.015) for y,z in arc],.10,'gold_plain',6)
    for s in(-1,1):
        out=[(y,z) for y,z in arc]
        with b.at(s*L/2,0,0,s*PI/2):
            b.extrude([(y*1.06,z*1.06) for y,z in arc],-.35,.0,mat if crystal else 'marble')
            if b.Q>.3:
                b.tube([(y*1.02,-.38,z*1.02) for y,z in arc],.14,'gold_plain',8)
                for q in(.72,.46): b.tube([(y*q,-.40,z*q+H*.05) for y,z in arc],.09,'gold_plain',6)
                with b.at(0,-.36,H*.34): 
                    b.push(Matrix.Rotation(PI/2,4,'X')); petals(b,.10*D*.4,0,8,D*.11,.10,'gold_plain'); b.pop()
    for i in range(n):
        with b.at((i-(n-1)/2)*L/max(n,1)*.98,0,H*.99): kalasha(b,H*.42)
@sized('r',2.2)
def chhatri(b,r,h,n=8,mat='marble',shaft=None,roof='dome',dome='gold',rail=True,pr=None,base=.35):
    if b.Q<.16:
        b.lathe([(r*1.1,0),(r*1.1,base)],mat,n); b.lathe([(r*.7,base),(r*.7,h)],mat,n); b.lathe([(r*1.4,h),(r*1.4,h+.3),(r*1.0,h+.6)],mat,n)
        with b.at(z=h+.6): (samvarana(b,r*1.7,r*1.3,3,mat) if roof=='samvarana' else b.lathe([(r*1.05,0),(r*.98,r*.35),(r*.6,r*.7),(r*.12,r*.9),(0,r*1.5)],dome,n))
        return
    P=ngon(n,r); b.sweep(ngon(n,r*1.14),[(0,0,0,base*.7,mat+'_trim','ratna'),(0,base*.7,.05,base,'gold_plain')]); b.cap(ngon(n,r*1.18),base,mat)
    pr=pr or max(.13,r*.075)
    for x,y in P:
        with b.at(x*.96,y*.96,base): pillar(b,h-base,pr,mat,shaft,cap=b.Q>.7)
    if rail and b.Q>.3:
        for i in range(n):
            if n>=8 and i==0: continue
            a,c=Vector(P[i])*.96,Vector(P[(i+1)%n])*.96; m=(a+c)/2; L=(c-a).length-pr*2; ang=math.atan2(c.y-a.y,c.x-a.x)
            with b.at(m.x,m.y,base,ang): b.box(0,0,0,L,.10,.75,'jali',mat); b.box(0,0,.75,L,.2,.10,mat)
    if b.Q>.3:
        for i in range(n):
            a,c=Vector(P[i])*.96,Vector(P[(i+1)%n])*.96; m=(a+c)/2; ang=math.atan2(c.y-a.y,c.x-a.x)
            with b.at(m.x,m.y,0,ang): cusp_arch(b,(c-a).length-pr*1.2,h-r*.55,r*.42,h,.14,mat,5)
    z=beam(b,ngon(n,r),h,mat,max(.2,r*.10)) if b.Q>.3 else (b.sweep(ngon(n,r*1.05),[(0,h,0,h+1,mat)]),h+1)[1]
    b.cap(ngon(n,r),h+.02,mat,False); chajja(b,ngon(n,r*1.02),z,r*.34,r*.16,mat)
    with b.at(z=z+.05):
        if roof=='dome': lotus_dome(b,r*1.0,r*.86,dome,max(12,n*3) if r<3 else 32)
        elif roof=='samvarana': samvarana(b,r*1.7,r*1.3,4,mat)
        elif roof=='shikhara': shikhara(b,r*1.7,r*3.0,mat,8,0)
@sized('w',3.4)
def jharokha(b,w=3.2,h=3.4,d=1.4,mat='marble',shaft='coral',roof='shala',glass='crystal'):
    """projecting balcony window; local wall plane y=0, projects to -Y; z=0 is balcony floor"""
    if b.Q<.24:
        b.box(0,-d/2,-.5,w,d,.7,mat); b.box(0,-d*.4,.2,w*.92,d*.8,h-.2,glass); b.box(0,-d/2,.2,w,d,.8,'jali'); b.box(0,-d/2,h-.3,w+.8,d+.8,.35,mat)
        with b.at(0,-d/2,h+.05): b.lathe([(d*.75,0),(d*.62,d*.4),(d*.25,d*.7),(0,d*1.15)],'gold_plain',8)
        return
    # corbels
    for x in np.linspace(-w*.40,w*.40,3 if b.Q>.3 else 2):
        with b.at(x,0,0,-PI/2): b.extrude([(0,-1.25),(d*.25,-1.2),(d*.30,-.8),(d*.62,-.72),(d*.66,-.35),(d*.98,-.28),(d*.98,0),(0,0)],-.13,.13,mat)
    P=[(-w/2,0),(-w/2,-d),(w/2,-d),(w/2,0)]; b.box(0,-d/2,0,w+.2,d,.22,mat,bottom=True); b.sweep(rect(w+.24,d+.02,0,-d/2-.01),[(0,.02,0,.20,mat+'_trim','beads')])
    z=.22; pr=.11
    for p0,p1 in((P[0],P[1]),(P[1],P[2]),(P[2],P[3])):
        a,c=Vector(p0),Vector(p1); m=(a+c)/2; ang=math.atan2(c.y-a.y,c.x-a.x)
        with b.at(m.x,m.y,z,ang): b.box(0,.08,0,(c-a).length,.09,.80,'jali',mat); b.box(0,.08,.80,(c-a).length,.20,.09,mat)
    xs=(-w/2+.1,-w/6,w/6,w/2-.1) if b.Q>.7 else (-w/2+.1,w/2-.1)
    for x in xs:
        with b.at(x,-d+.12,z): pillar(b,h-z-.1,pr,mat,shaft,cap=False)
    if b.Q>.3:
        sp=(xs[1]-xs[0]);
        for i in range(len(xs)-1): cusp_arch(b,xs[i+1]-xs[i]-.18,h-1.0,.55,h,.12,mat,5,y=-d+.12) if 0 else None
        for i in range(len(xs)-1):
            with b.at((xs[i]+xs[i+1])/2,-d+.12,0): cusp_arch(b,xs[i+1]-xs[i]-.16,h-.95,.5,h,.12,mat,5)
    # doorway glow behind
    b.box(0,-.05,.22,w*.62,.10,h-.7,glass)
    R=rect(w+.1,d+.1,0,-d/2); b.sweep(R,[(0,h-.05,0,h+.25,mat+'_trim','swag')]); b.cap(R,h-.05,mat,False); chajja(b,R,h+.35,.55,.26,mat); 
    with b.at(0,-d/2,h+.45):
        if roof=='shala': shala(b,w*.96,d*1.15,d*.75,'gold',3 if b.Q>.3 else 1)
        else: lotus_dome(b,min(w,d*1.6)*.48,d*.7,'gold',16)
def door(b,w,h,mat='marble',leaf=True,open_=0,cusps=7):
    """ornate doorway on wall plane y=0 facing -Y"""
    if b.Q<.24: b.box(0,-.1,0,w*1.5,.3,h*1.25,mat); b.box(0,-.2,0,w,.2,h,'door'); return
    f=w*.16
    b.sweep([(-w/2-f,.0),(-w/2-f,-.30),(-w/2,-.30),(-w/2,0)],[(0,0,0,h,mat+'_trim','niche')] if 0 else [(0,0,0,h*1.0,mat)],False)
    for sx in(-1,1):
        x=sx*(w/2+f/2); b.box(x,-.15,0,f,.34,h,mat); b.sweep(rect(f*1.04,.38,x,-.15),[(0,h*.02,0,h*.02+f*1.2,mat+'_trim','niche')])
        with b.at(x,-.42,0): pillar(b,h,min(.24,f*.42),mat,'coral',cap=False)
    b.box(0,-.2,h,w+3*f,.5,f*1.3,mat); b.sweep(rect(w+3*f+.04,.54,0,-.2),[(0,h+.05,0,h+f*1.25,mat+'_trim','scroll')]); 
    with b.at(0,-.2,h+f*1.3): 
        cusp=[(-w*.62,0),(w*.62,0),(w*.50,w*.10),(w*.36,w*.14),(w*.28,w*.24),(w*.12,w*.28),(0,w*.42),(-w*.12,w*.28),(-w*.28,w*.24),(-w*.36,w*.14),(-w*.50,w*.10)]; b.extrude(cusp,-.18,.18,'gold')
        with b.at(0,0,w*.42): kalasha(b,w*.22)
    with b.at(0,-.05,0): cusp_arch(b,w,h*.66,h*.26,h,.25,mat,cusps)
    if leaf:
        for sx in(-1,1):
            with b.at(sx*w/2,.05,0,-sx*open_): 
                P=[[(0,0,0),(-sx*w/2*.98,0,0)],[(0,0,h*.96),(-sx*w/2*.98,0,h*.96)]]; U=[[(0,0),(1,0)],[(0,h*.96/w),(1,h*.96/w)]]
                b.grid(P if sx<0 else [r[::-1] for r in P],U if sx<0 else [r[::-1] for r in U],'door',False); b.grid([[ (x,.12,z) for x,_,z in r][::-1] for r in P] if sx<0 else [[(x,.12,z) for x,_,z in r] for r in P],[r[::-1] for r in U] if sx<0 else U,'door',False)
def storey(b,poly,z,h,mat='marble',wall=None,win=3.4,glass='crystal',base=True,eave=1.0,par=True,frieze='niche',pil=True):
    """a full storey around a plan: base mouldings, pilastered wall with lattice windows, frieze, eave, parapet. returns z of roof"""
    wall=wall or mat; T=mat+'_trim'; S=[]; zz=z
    if base: S+=[(.16,z,.16,z+.22,mat),(.16,z+.22,.05,z+.42,T,'lotus'),(.05,z+.42,.05,z+.50,'gold_plain'),(.05,z+.5,0,z+.52,mat)]; zz=z+.52
    ft=min(1.15,h*.24); zt=z+h-ft; S+=[(0,zz,0,zt,wall),(0,zt,.08,zt+.04,'gold_plain'),(.08,zt+.04,.08,zt+ft*.58,T,'swag' if frieze=='niche' else frieze),(.08,zt+ft*.58,.22,zt+ft*.86,T,'lotus'),(.22,zt+ft*.86,.22,zt+ft,'gold_plain')]
    b.sweep(poly,S); n=len(poly)
    for i in range(n):
        a,c=Vector(poly[i]),Vector(poly[(i+1)%n]); L=(c-a).length; 
        if L<1.4: continue
        d=(c-a)/L; ang=math.atan2(d.y,d.x); k=max(1,int(L/win)); hw=zt-zz
        for j in range(k):
            q=a+d*(L*(j+.5)/k); ww=min(L/k*.46,1.9); wh=min(hw*.74,ww*2.1)
            with b.at(q.x,q.y,zz+hw*.10,ang):
                if b.Q>.26:
                    b.box(0,-.02,0,ww,.10,wh,glass); b.box(0,-.075,0,ww*.98,.03,wh*.42,'jali')
                    for sx in(-1,1): b.box(sx*(ww/2+.10),-.08,-.12,.20,.26,wh+.12,mat)
                    b.box(0,-.10,wh,ww+.62,.32,.20,mat); b.extrude([(-ww*.62,wh+.2),(ww*.62,wh+.2),(ww*.42,wh+.30),(ww*.26,wh+.50),(0,wh+.80),(-ww*.26,wh+.50),(-ww*.42,wh+.30)],-.20,-.02,'gold'); b.box(0,-.12,-.24,ww+.5,.34,.14,mat)
                else: P0=[(-ww/2,-.03),(ww/2,-.03)]; b.sweep(P0,[(0,0,0,wh,glass)],False)
        if pil and b.Q>.5:
            for j in range(k+1):
                q=a+d*(L*j/k); 
                with b.at(q.x,q.y,zz,ang): b.box(0,-.02,0,.42,.30,hw,mat); b.box(0,-.04,hw*.30,.50,.34,.16,'gold_plain'); b.box(0,-.04,hw-.35,.54,.38,.30,mat)
    zr=chajja(b,[(x,y) for x,y in poly],z+h,eave,eave*.45,mat) if eave else z+h
    b.cap(poly,z+h+.02,mat)
    if par: parapet(b,poly,z+h,1.05,mat)
    return z+h
def hall(b,w,d,h,nx,ny,mat='marble',shaft='coral',r=.38,z=0,arches=True,skip=None):
    """open pillared hall grid"""
    xs=np.linspace(-w/2,w/2,nx); ys=np.linspace(-d/2,d/2,ny)
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):
            if skip and skip(i,j): continue
            with b.at(x,y,z): pillar(b,h,r,mat,shaft,rich=2)
            if arches and b.Q>.3:
                if i<nx-1 and j in(0,ny-1) and not(skip and skip(i+1,j)):
                    with b.at((x+xs[i+1])/2,y,z): cusp_arch(b,xs[i+1]-x-2.2*r,h-1.9,1.35,h,.30,mat,7)
                if j<ny-1 and i in(0,nx-1) and not(skip and skip(i,j+1)):
                    with b.at(x,(y+ys[j+1])/2,z,PI/2): cusp_arch(b,ys[j+1]-y-2.2*r,h-1.9,1.35,h,.30,mat,7)

# ==================================================================== output
def build(b,name,maxlen=2.4,ao=True,ao_dist=6.0,samples=48,ground=True):
    """turn a builder into a Blender object with baked vertex AO"""
    V=np.vstack(b.V); UV=np.vstack(b.U); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],b.F); 
    for m in b.mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index',b.M); me.polygons.foreach_set('use_smooth',b.S)
    li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); ul=me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',UV[li].ravel()); me.update()
    bm=bmesh.new(); bm.from_mesh(me)
    if maxlen:
        for _ in range(4):
            e=[e for e in bm.edges if e.calc_length()>maxlen]
            if not e: break
            bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='SHORT_EDGE'); 
    bad=[f for f in bm.faces if f.calc_area()<1e-8]; bmesh.ops.delete(bm,geom=bad,context='FACES'); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    if ao: bake_ao(ob,ao_dist,samples,ground)
    print(f'  {name}: {len(me.polygons)} tris {len(me.vertices)} verts',flush=True); return ob
def bake_ao(ob,dist,samples,ground=True):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=False
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; sc.cycles.device='GPU'
    except Exception as e: print('cpu bake',e)
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=dist; me=ob.data
    ca=me.color_attributes.new('Col','BYTE_COLOR','POINT') if 'Col' not in me.color_attributes else me.color_attributes['Col']; me.color_attributes.active_color=ca; me.attributes.render_color_index=0
    others=[o for o in sc.objects if o!=ob]; hid=[(o,o.hide_render) for o in others]; [setattr(o,'hide_render',True) for o in others]; g=None
    if ground:
        gm=bpy.data.meshes.new('g'); gm.from_pydata([(-500,-500,-.02),(500,-500,-.02),(500,500,-.02),(-500,500,-.02)],[],[(0,1,2,3)]); g=bpy.data.objects.new('g',gm); sc.collection.objects.link(g)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    if g: bpy.data.objects.remove(g)
    [setattr(o,'hide_render',h) for o,h in hid]
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def export(name,obs,blend=True):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]
    os.makedirs(f'{ROOT}/assets_raw',exist_ok=True); p=f'{ROOT}/assets_raw/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=p,use_selection=True,export_format='GLB',export_yup=True,export_apply=False,export_normals=True,export_texcoords=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_materials='EXPORT',export_image_format='NONE',export_animations=False)
    if blend: os.makedirs(f'{ROOT}/blender/scenes',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/blender/scenes/{name}.blend',compress=True)
    print('exported',name,round(os.path.getsize(p)/1e6,2),'MB',flush=True)
