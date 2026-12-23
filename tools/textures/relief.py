"""Heightfield relief toolkit: draw motifs as masks, inflate them with a distance transform, derive normal/AO maps."""
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
rng = np.random.default_rng(1008)

def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def dome(x): x=np.clip(x,0,1); return np.sqrt(1-(1-x)**2)

class Relief:
    """W must tile horizontally (tx) and optionally vertically (ty)."""
    def __init__(s,W,H,ss=2,tx=True,ty=False):
        s.W,s.H,s.ss,s.tx,s.ty=W,H,ss,tx,ty
        s.h=np.zeros((H*ss,W*ss),np.float32); s.tag=np.zeros_like(s.h)
    def mask(s,draw):
        """draw(d, X, Y) with X,Y mapping functions; repeated for wrap."""
        im=Image.new('L',(s.W*s.ss,s.H*s.ss)); d=ImageDraw.Draw(im)
        oxs=(-s.W,0,s.W) if s.tx else (0,); oys=(-s.H,0,s.H) if s.ty else (0,)
        for ox in oxs:
            for oy in oys: draw(Pen(d,s.ss,ox,oy))
        return np.asarray(im)>127
    def add(s,draw,r,amp,base=0,shape=dome,tag=0,mode='max'):
        m=s.mask(draw) if callable(draw) else draw
        d=s.edt(m)/(r*s.ss)
        h=np.where(m,base+amp*shape(d),-9)
        if mode=='max': t=h>s.h; s.h=np.maximum(s.h,h)
        elif mode=='over': t=m; s.h=np.where(m,h,s.h)
        elif mode=='add': t=m; s.h=s.h+np.where(m,amp*shape(d),0)
        elif mode=='cut': t=m&False; s.h=s.h-np.where(m,amp*shape(d),0)
        if tag: s.tag=np.where(t&m,tag,s.tag)
        return m
    def edt(s,m):
        """distance inside mask, wrap-aware, computed only inside the mask's bounding box"""
        ys=np.flatnonzero(m.any(1)); xs=np.flatnonzero(m.any(0)); H,W=m.shape
        if not len(ys): return np.zeros(m.shape,np.float32)
        y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
        if (s.tx and x0==0 and x1==W) or (s.ty and y0==0 and y1==H):   # may wrap: pad
            p=int(min(W//4,200)); px=p if s.tx else 0; py=p if s.ty else 0
            d=ndi.distance_transform_edt(np.pad(m,((py,py),(px,px)),mode='wrap'))
            return d[py:d.shape[0]-py or None, px:d.shape[1]-px or None].astype(np.float32)
        out=np.zeros(m.shape,np.float32); ey0,ey1,ex0,ex1=y0>0,y1<H,x0>0,x1<W
        c=np.pad(m[y0:y1,x0:x1],((int(ey0),int(ey1)),(int(ex0),int(ex1)))); d=ndi.distance_transform_edt(c)
        out[y0:y1,x0:x1]=d[int(ey0):c.shape[0]-int(ey1),int(ex0):c.shape[1]-int(ex1)]; return out
    def down(s,a): return a.reshape(s.H,s.ss,s.W,s.ss).mean((1,3))
    def height(s): return s.down(s.h)
    def tags(s,t): return s.down((s.tag==t).astype(np.float32))

class Pen:
    def __init__(p,d,ss,ox,oy): p.d,p.s,p.ox,p.oy=d,ss,ox,oy
    def pt(p,x,y): return ((x+p.ox)*p.s,(y+p.oy)*p.s)
    def poly(p,pts,f=255): p.d.polygon([p.pt(*q) for q in pts],fill=f)
    def circ(p,x,y,r,f=255): a=p.pt(x-r,y-r); b=p.pt(x+r,y+r); p.d.ellipse([a,b],fill=f)
    def ell(p,x,y,rx,ry,rot=0,f=255):
        c,s=math.cos(rot),math.sin(rot)
        p.poly([(x+rx*math.cos(t)*c-ry*math.sin(t)*s, y+rx*math.cos(t)*s+ry*math.sin(t)*c) for t in np.linspace(0,2*math.pi,48,endpoint=False)],f)
    def rect(p,x0,y0,x1,y1,f=255): p.d.rectangle([p.pt(x0,y0),p.pt(x1,y1)],fill=f)
    def line(p,pts,w,f=255):
        """polyline with optional per-point widths, round joints"""
        ws=w if hasattr(w,'__len__') else [w]*len(pts)
        P=[];
        for i,((x,y),wi) in enumerate(zip(pts,ws)):
            a=p.pt(x-wi/2,y-wi/2); b=p.pt(x+wi/2,y+wi/2); p.d.ellipse([a,b],fill=f)
            if i:
                (x0,y0),w0=pts[i-1],ws[i-1]; dx,dy=x-x0,y-y0; L=math.hypot(dx,dy) or 1; nx,ny=-dy/L/2,dx/L/2
                p.poly([(x0+nx*w0,y0+ny*w0),(x+nx*wi,y+ny*wi),(x-nx*wi,y-ny*wi),(x0-nx*w0,y0-ny*w0)],f)

def petal(cx,cy,ang,L,Wd,n=18,tip=1.6,r0=0):
    """pointed lotus petal outline from (cx,cy) along ang"""
    pts=[]
    for t in np.linspace(0,1,n): pts.append((r0+t*L, Wd/2*(math.sin(math.pi*min(1,t**0.8))**0.8)*(1-0.15*t) if t<1 else 0))
    pts=pts+[(x,-y) for x,y in pts[::-1]]
    c,s=math.cos(ang),math.sin(ang)
    return [(cx+x*c-y*s,cy+x*s+y*c) for x,y in pts]

def spiral(cx,cy,r0,r1,a0,turns,n=40):
    return [(cx+(r0+(r1-r0)*t)*math.cos(a0+turns*2*math.pi*t),cy+(r0+(r1-r0)*t)*math.sin(a0+turns*2*math.pi*t)) for t in np.linspace(0,1,n)]

def bez(p0,p1,p2,p3,n=24):
    t=np.linspace(0,1,n)[:,None]; P=(1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3); return [tuple(q) for q in P]

def fbm(H,W,oct=6,base=4,seed=0,gain=.5,ax=1):
    """tileable fractal noise 0..1"""
    r=np.random.default_rng(seed); out=np.zeros((H,W),np.float32); a=1; tot=0
    for o in range(oct):
        f=base*2**o; fy=max(1,int(f*H/W)) ; g=r.random((fy,max(1,int(f/ax)))).astype(np.float32)
        z=ndi.zoom(np.pad(g,3,mode='wrap'),(H/fy,W/g.shape[1]),order=3,grid_mode=True,mode='nearest')
        oy,ox=int(3*H/fy),int(3*W/g.shape[1]); z=z[oy:oy+H,ox:ox+W]
        out+=a*z; tot+=a; a*=gain
    out/=tot; return (out-out.min())/(out.max()-out.min())

def normal(h,strength):
    """h in arbitrary units, wrap both axes; returns uint8 OpenGL normal"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*strength; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*strength
    n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    return ((n*.5+.5)*255+.5).astype(np.uint8)

def cavity(h,scales=(3,9,27),k=1.0):
    o=np.zeros_like(h)
    for s in scales:
        o+=np.clip(ndi.gaussian_filter(h,s,mode='wrap')-h,0,None)
    return np.clip(1-k*o,0,1)

def save(name,a,q=90,lossless=False):
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'public/textures/{name}.webp',quality=q,method=4,lossless=lossless)
def col(*c): return np.array(c,np.float32)
def orm(ao,ro,me): return np.dstack([ao*255,ro*255,me*255])
