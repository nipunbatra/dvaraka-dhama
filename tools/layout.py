"""City plan. Writes data/layout.json, consumed by the web app and by the Blender film renderer.
World: metres, X east, Z south (glTF), Y up. Sea level y=0, city ground y=8. An artistic plan, not a historical one:
the text gives avenues, crossings, markets, parks, gateways and the palace quarter, but no map."""
import json,math,random
R=random.Random(1950); PI=math.pi; G=8.0
inst=[]                         # [asset,x,y,z,rotY,scale]
occ=[]                          # occupied circles (x,z,r) for planting and placing
def put(a,x,z,rot=0,s=1,y=G,r=None):
    inst.append([a,round(x,2),round(y,2),round(z,2),round(rot,4),round(s,3)])
    if r: occ.append((x,z,r))
def free(x,z,r): return all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in occ)
S,N,E,W=0,PI,PI/2,-PI/2        # facing: 0 = +Z (south)
# ---------------------------------------------------------------- shoreline and ramparts
def wall_path():
    """rounded-rectangle rampart, south face at z=0, city stretching north"""
    X=462;Z0=0;Z1=-1010;c=150;pts=[]
    def arc(cx,cz,a0,a1):
        for i in range(0,9): a=a0+(a1-a0)*i/8; pts.append((cx+c*math.cos(a),cz+c*math.sin(a)))
    pts.append((21,0)); arc(X-c,Z0-c,PI/2,0); arc(X-c,Z1+c,0,-PI/2); arc(-X+c,Z1+c,-PI/2,-PI); arc(-X+c,Z0-c,PI,PI/2); pts.append((-21,0)); return pts
wp=wall_path(); L=24.0
def along(pts):
    out=[];carry=0
    for (x0,z0),(x1,z1) in zip(pts,pts[1:]):
        d=math.hypot(x1-x0,z1-z0); n=max(1,round(d/L)); sc=d/(n*L); ux,uz=(x1-x0)/d,(z1-z0)/d
        for i in range(n):
            t=(i+.5)*d/n; out.append((x0+ux*t,z0+uz*t,math.atan2(-uz,ux),sc,i==0,(x0,z0)))
    return out
segs=along(wp); k=0
for x,z,rot,sc,first,p in segs:
    # outward = right-hand side walking south gate -> east -> north; wall front is +Z local
    inst.append(['wall_seg',round(x,2),G-3.2,round(z,2),round(rot,4),[round(sc,4),1,1]])
    if first or k%4==0: a=rot; ex=x-math.cos(a)*L/2*sc; ez=z+math.sin(a)*L/2*sc; put('bastion',ex,ez,rot,1,G-3.2,8)
    k+=1
put('gate',0,0,S,1,G,24)
# ---------------------------------------------------------------- harbour
for i in range(5): put('pier',0,14+12+14*i+7,0,1,G-2.2 if i==0 else G-2.2)   # processional quay at city level
for sx in(-1,1):
    for i in range(6): put('pier',sx*(20+20*i),26+7,0,1,0.6)
    for i in range(3): put('pier',sx*100,47+14*i,0,1,0.6)
    for i in range(3): put('lamp_pillar',sx*8.2,24+i*22,0,1,G)
put('lighthouse',-190,64,S,1,2.0,14); put('lighthouse',190,64,S,.8,2.0,14)
boats=[(-34,60,.3),(38,66,-2.4),(-62,52,1.2),(66,50,-1.6),(-118,74,.8),(124,84,2.2),(-24,150,2.9),(56,210,.4),(-90,260,2.0),(150,320,.9),(20,380,3.0),(-190,190,1.3),(230,170,-.8)]
# ---------------------------------------------------------------- royal avenue (raja-marga), 40 m wide, z -24 .. -400
AV=20
for z in(-34,-120,-272,-368): put('torana',0,z,0,1.25)
for i in range(16):
    z=-36-i*23.5
    if -232<z<-168: continue
    for sx in(-1,1): put('lamp_pillar',sx*10.6,z,0,1.15); put('flagpole',sx*14.4,z-11,0 if sx>0 else PI,1)
hs=['house_a','house_b','house_c','house_d','house_e']; hw=dict(house_a=15,house_b=17,house_c=14,house_d=19,house_e=16)
def row(x0,z0,dx,dz,length,face,gap=2.2,scl=(.95,1.12),avoid=(),set_=hs):
    """fill a street frontage with houses; (dx,dz) is the street direction"""
    t=0;last=None
    while True:
        h=R.choice([a for a in set_ if a!=last]);s=R.uniform(*scl);w=hw[h]*s
        if t+w>length: break
        x,z=x0+dx*(t+w/2),z0+dz*(t+w/2)
        if free(x,z,w*.46) : put(h,x,z,face+R.uniform(-.01,.01),s,G,w*.50); last=h
        t+=w+gap
# keep-outs for landmarks, before houses
KEEP=dict(plaza=(0,-200,34),sudharma=(160,-200,72),lotus=(0,-478,70),rukmini=(0,-585,72),satya=(196,-560,72),jamb=(-196,-560,58),mandir=(-150,-300,40),garden_w=(-196,-430,52),garden_e=(196,-420,52))
occ+= [v for v in KEEP.values()]; occ+=[(x,-585,40) for x in(-46,46)]+[(0,z,30) for z in(-440,-520)]+[(x,-478,40) for x in(-40,40)]
row(-31,-26,0,-1,142,E); row(31,-26,0,-1,142,W)                    # avenue, south half
row(-31,-236,0,-1,150,E); row(31,-236,0,-1,150,W)                  # avenue, north half
# crossing with standard and fountains
put('dhvaja',0,-200,0,1.15,G,6)
for sx in(-1,1):
    for sz in(-1,1): put('fountain',sx*21,-200+sz*21,0,1,G,6)
# market street west of the crossing
for i in range(6):
    put('market',-52-i*29,-184.5,N,1,G,13); put('market',-52-i*29,-215.5,S,1,G,13)
for i in range(5): put('torana',-38-i*44,-200,E,.95) if i in(0,2,4) else None
# Sudharma east of the crossing
put('sudharma',160,-200,W,1,G); 
for i in range(5):
    for sz in(-1,1): put('lamp_pillar',46+i*14,-200+sz*9,0,1.1); put('flagpole',53+i*14,-200+sz*12,0,1)
put('torana',44,-200,E,1.15)
# temple
put('mandir',-150,-300,S,1.0,G)
# residential lanes
for x in(-78,-112,-146,-180,-214,-248,-282,-316,-350,-384):
    if abs(x)<240: row(x,-30,0,-1,128,E if (x//34)%2 else W)
    else: row(x,-60,0,-1,330,E if (x//34)%2 else W)
for x in(78,112,146,180,214,248,282,316,350,384):
    row(x,-30,0,-1,96,W if (x//34)%2 else E)
    if x>250: row(x,-140,0,-1,250,W if (x//34)%2 else E)
for x in(-80,-114): row(x,-250,0,-1,110,E)
for x in(74,108): row(x,-286,0,-1,80,W)
# service quarter
for i in range(4): put('stable',300+i*0,-300-i*20,W,1,G,16) if free(300,-300-i*20,10) else None
for i,(x,z) in enumerate(((-262,-250),(-262,-280),(262,-262),(262,-290))): put('treasury',x,z,E if x<0 else W,1,G,14)
# ---------------------------------------------------------------- lotus lake and the three great palaces
LAKE=dict(x=0,z=-468,rx=62,rz=52,y=G-1.2)
n=44
put('palace_rukmini',0,-590,S,1,G); put('palace_satyabhama',196,-560,S,1,G); put('palace_jambavati',-196,-560,S,1,G)
for i in range(11): put('bridge',0,-418-i*10,0,1,G)
put('garden_pavilion',-34,-462,0,1,G-.9); put('garden_pavilion',34,-474,0,1,G-.9)
for i in range(4): put('torana',0,-400,0,1.25) if i==0 else None
for x,z in((-150,-430),(-232,-436),(-196,-400),(150,-420),(232,-416),(196,-450)): put('garden_pavilion',x,z,0,.9,G,8)
for x,z in((-196,-436),(196,-420)): put('fountain',x,z,0,1.3,G,8)
# other queens' residences: rows of palaces filling the northern quarter (16,000 and more in the text)
qs=['qpalace_a','qpalace_b']
for j,z in enumerate((-700,-764,-828,-892,-956)):
    for i in range(-6,7):
        x=i*62+(31 if j%2 else 0)
        lim=430 if z>-880 else 380-(-880-z)*.6
        if abs(x)>lim: continue
        put(qs[(i+j)%2],x,z,S,R.uniform(.95,1.08),G,25)
for x in(-300,-360,300,360,-405,405):
    for z in(-450,-510,-570,-630): 
        if abs(x)<=360 or z<-440: put(qs[(int(x)+int(z)//60)%2],x,z,E if x<0 else W,.92,G,24)
# ---------------------------------------------------------------- devotional tableaux and welcome offerings
put('tableau_throne',0,-602.4,S,1,G+4.27); put('tableau_narada',-6.4,-597.4,1.9,1,G+3.66)
put('tableau_throne',172.7,-200,W,1.05,G+3.75+1.1); put('tableau_dice',196,-585.8,S,1.1,G+3.36)
put('tableau_yajna',-196,-560,S,1.15,G+3.63); put('tableau_cradle',-196,-579.5,S,1.1,G+3.27)
for i in range(16):
    z=-30-i*23.5
    if -232<z<-168: continue
    for sx in(-1,1): put('purna_kumbha',sx*20.6,z,0,1.25); put('pots',sx*21.6,z-9,R.uniform(0,6),1)
for sx in(-1,1):
    for z in(12,24): put('purna_kumbha',sx*5.9,z,0,1.4)
    for i in range(7): put('purna_kumbha',sx*12.6,-555-0*i,0,1.2) if i==0 else None
for i in range(9): put('pots',-60-i*17,-207+14*(i%2),R.uniform(0,6),1.0)
for i in range(120):   # lamps along the lake edge and causeway
    a=i/120*2*PI; x=math.cos(a)*(LAKE['rx']+4.3); z=LAKE['z']+math.sin(a)*(LAKE['rz']+4.3)
    if abs(x)>5: put('diya',x,z,0,2.4,G+.36)
for i in range(18):
    for sx in(-1,1): put('diya',sx*2.9,-416-i*6,0,2.4,G+.02)
for i in range(16):
    for sx in(-1,1): put('diya',sx*(3+i*.0+.6*(i%4)*4.6),-553.2-.42*0,0,2.4,G) if i<4 else None
for x,z,r in((9.2,-96,PI),(-8.6,-300,0),(60,-190,W),(-6.8,-392,0)): put('chariot',x,z,r,1.0,G)
# ---------------------------------------------------------------- far city: horizon districts beyond the inner rampart (scale, not survey)
far=[]
for i in range(1500):
    a=R.uniform(-PI*.98,-PI*.02); d=640+2900*R.random()**1.15; x=math.cos(a)*d*1.25; z=-560+math.sin(a)*d
    if abs(x)<540 and z>-1090: continue
    if z>-260-abs(x)*.12: continue
    far.append([round(x,1),round(z,1),round(R.choice((0,E,N,W))+R.uniform(-.05,.05),3),round(R.uniform(.9,1.7),3)])
# ---------------------------------------------------------------- planting
plant=[]
def tree(a,x,z,s=1.,y=G): plant.append([a,round(x,2),y,round(z,2),round(R.uniform(0,2*PI),3),round(s*R.uniform(.88,1.14),3)])
for i in range(30):                               # avenue trees
    z=-42-i*11.8
    if -238<z<-162: continue
    for sx in(-1,1): tree(('tree_ashoka_a','tree_champak_a','tree_kadamba_a')[i%3],sx*18.6,z,.62)
def scatter(cx,cz,rx,rz,n,kinds,mind,s=1,ell=True,excl=()):
    done=[];tries=0
    while len(done)<n and tries<n*60:
        tries+=1;x,z=cx+R.uniform(-rx,rx),cz+R.uniform(-rz,rz)
        if ell and ((x-cx)/rx)**2+((z-cz)/rz)**2>1: continue
        if any((x-a)**2+(z-b)**2<mind**2 for a,b in done) or any((x-a)**2+(z-b)**2<c*c for a,b,c in excl): continue
        done.append((x,z)); tree(R.choice(kinds),x,z,s)
    return done
big=['tree_mango_a','tree_mango_b','tree_kadamba_a','tree_ashoka_a','tree_champak_a','tree_palasha_a','tree_banyan_a']
pav=[(-150,-430,9),(-232,-436,9),(-196,-400,9),(150,-420,9),(232,-416,9),(196,-450,9),(-196,-436,12),(196,-420,12)]
paths=[(-196+i*7,-436,3.5) for i in range(-8,18)]+[(-196,-436+i*7,3.5) for i in range(-8,9)]+[(196+i*7,-420,3.5) for i in range(-18,9)]+[(196,-420+i*7,3.5) for i in range(-8,9)]
scatter(-196,-430,60,46,46,big,9,.95,True,pav+paths); scatter(196,-424,60,46,46,big,9,.95,True,pav+paths)
shr=['shrub_jasmine','shrub_hibiscus','shrub_fern','flowerbed_white','flowerbed_red','flowerbed_yellow']
scatter(-196,-430,58,44,260,shr,2.6,1.1,True,pav+paths); scatter(196,-424,58,44,260,shr,2.6,1.1,True,pav+paths)
for i in range(64):                              # ring round the lake
    a=i/64*2*PI; x=math.cos(a)*(LAKE['rx']+17+R.uniform(-3,4)); z=LAKE['z']+math.sin(a)*(LAKE['rz']+13+R.uniform(-3,3))
    if abs(x)<16 or z<-522: continue
    tree(R.choice(big[:6]),x,z,.85)
for i in range(150):
    a=R.uniform(0,2*PI); x=math.cos(a)*(LAKE['rx']+9+R.uniform(-2,3)); z=LAKE['z']+math.sin(a)*(LAKE['rz']+7+R.uniform(-1.5,2))
    if abs(x)<10 or z<-521: continue
    tree(R.choice(shr),x,z,1.1)
tree('tree_parijata_a',196,-556,1.5,G+3)       # the celebrated tree in Satyabhama's court; court floor is +3.0
for sx in(-1,1):
    for z in(-548,-566): tree('tree_parijata_a',196+sx*9,z,.62,G+3)
    for z in(-582,-572,-540): tree('tree_champak_a',sx*74,z,.8); tree('tree_ashoka_a',sx*82,z-6,.8)
for sx in(-1,1):                                  # lawns between the three great palaces
    for i in range(6):
        for j in range(5):
            x,z=sx*(75+i*12.5),-543-j*15.5
            if (i+j)%2==0: tree(['tree_champak_a','tree_ashoka_a','tree_kadamba_a','tree_mango_b','tree_palasha_a'][(i*2+j)%5],x+R.uniform(-1.5,1.5),z+R.uniform(-1.5,1.5),R.uniform(.78,.98))
            else:
                for _ in range(4): tree(R.choice(shr),x+R.uniform(-4,4),z+R.uniform(-4,4),1.15)
for i in list(inst):                              # a garden round every queen's palace
    if not i[0].startswith('qpal'): continue
    hx,hz_=((21,15) if i[0][-1]=='a' else (18,18)); c,s=math.cos(i[4]),math.sin(i[4]); k=0
    for ux,uz in((-1,1),(1,1),(-1,-1),(1,-1),(-.45,1),(.45,1)):
        lx,lz=ux*(hx+4.2),uz*(hz_+4.4); x,z=i[1]+lx*c+lz*s,i[3]-lx*s+lz*c; k+=1
        if any(abs(x-j[1])<20 and abs(z-j[3])<18 for j in inst if j[0].startswith('qpal') and j is not i): continue
        if k<=4 and R.random()<.8: tree(R.choice(['tree_mango_a','tree_ashoka_a','tree_champak_a','tree_kadamba_a','palm_coconut_a']),x,z,R.uniform(.7,.92))
        else:
            for _ in range(3): tree(R.choice(shr),x+R.uniform(-2.5,2.5),z+R.uniform(-1.5,1.5),1.1)
for cx,cz,rx,rz in((-150,-306,66,68),(112,-316,60,62)):   # temple lawn and the eastern lawn
    for i in range(46):
        a=R.uniform(0,2*PI); d=R.uniform(.72,1.) if cx<0 else math.sqrt(R.random()); x,z=cx+math.cos(a)*d*rx,cz+math.sin(a)*d*rz
        if abs(x)<24 or any((x-j[1])**2+(z-j[3])**2<11.5**2 for j in inst if j[0].startswith(('house','treas','qpal'))) or abs(z+232)<7 or z>-238 or z<-388: continue
        if i%3==0 and all((x-p[1])**2+(z-p[3])**2>49 for p in plant if p[0].startswith(('tree','palm'))): tree(R.choice(big[:6]),x,z,R.uniform(.7,.9))
        else:
            for _ in range(3): tree(R.choice(shr),x+R.uniform(-2,2),z+R.uniform(-2,2),1.1)
for i in range(620):                              # groves among the far districts
    x,z=R.uniform(-2300,2300),-1060-R.random()**1.5*1700; tree(R.choice(['tree_mango_a','tree_banyan_a','tree_ashoka_a','palm_coconut_a','tree_champak_a','tree_mango_b']),x,z,R.uniform(1.0,1.6),6+max(0,-z-1000)*.012)
hz=[(i[1],i[3]) for i in inst if i[0].startswith(('house','qpal','treas'))]
for x,z in hz:                                   # courtyard and lane trees near houses
    for _ in range(1):
        a=R.uniform(0,2*PI); px,pz=x+math.cos(a)*11.5,z+math.sin(a)*11.5
        if abs(px)<24: continue
        if all((px-a1)**2+(pz-b1)**2>8.2**2 for a1,b1 in hz) and not any((px-c[0])**2+(pz-c[1])**2<(c[2]*.8)**2 for c in KEEP.values()): tree(R.choice(['tree_mango_a','tree_ashoka_a','tree_champak_a','palm_coconut_a','plant_banana_a','tree_palasha_a']),px,pz,.72)
for i in range(190):                              # coconut fringe outside the ramparts
    x,z,rot,sc,f,p=R.choice(segs); d=R.uniform(9,24); ox,oz=math.sin(rot),math.cos(rot); px,pz=x+ox*d+R.uniform(-10,10),z+oz*d+R.uniform(-10,10)
    if abs(px)<118 and pz>0: continue
    if pz>58: continue
    tree(R.choice(['palm_coconut_a','palm_coconut_b']),px,pz,1.05,3.0)
for sx in(-1,1):                                  # festive plantains at gate and toranas (SB 1.11.13)
    for z in(18,-18): 
        for d in(0,1.8): tree('plant_banana_a',sx*(7.6+d),z,1.1)
    for z in(-34,-120,-272,-368): tree('plant_banana_a',sx*8.9,z+1.2,1.0)
# ---------------------------------------------------------------- lotuses on the lake
lotus=[]
for i in range(1500):
    a=R.uniform(0,2*PI); d=math.sqrt(R.random()); x=math.cos(a)*d*(LAKE['rx']-4); z=LAKE['z']+math.sin(a)*d*(LAKE['rz']-4)
    c=math.sin(x*.09+1.3)+math.sin(z*.11-.4)+math.sin((x+z)*.05)
    if abs(x)<6.5 or c<.25-.9*max(0,d-.72)*3: continue
    if any((x-p)**2+(z-q)**2<8.6**2 for p,q in((-34,-462),(34,-474))): continue
    k='lotus_pads_a' if R.random()<.5 else 'lotus_pads_b'
    if all((x-l[1])**2+(z-l[3])**2>2.1**2 for l in lotus if l[0].startswith('lotus_p')): lotus.append([k,round(x,2),LAKE['y'],round(z,2),round(R.uniform(0,6.28),2),round(R.uniform(.8,1.25),2)])
    else: continue
    for _ in range(R.choice((0,1,1,2))):
        col='pink' if math.sin(x*.05+z*.03)>-.2 else R.choice(('white','blue','red')); f='lotus_bud_pink' if col=='pink' and R.random()<.22 else 'lotus_flower_'+col
        lotus.append([f,round(x+R.uniform(-1,1),2),LAKE['y'],round(z+R.uniform(-1,1),2),round(R.uniform(0,6.28),2),round(R.uniform(.85,1.35),2)])
out=dict(ground=G,lake=LAKE,wall=[[round(x,2),round(z,2)] for x,z in wp],inst=inst,far=far,plant=plant,lotus=lotus,boats=boats)
json.dump(out,open('data/layout.json','w'),separators=(',',':'))
from collections import Counter; print(Counter(i[0] for i in inst)); print(Counter(p[0] for p in plant)); print(len(far),'far',Counter(l[0] for l in lotus))
