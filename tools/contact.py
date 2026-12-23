import sys; from PIL import Image
out,w,*fs=sys.argv[1:]; w=int(w); ims=[Image.open(f).convert('RGB') for f in fs]; ims=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in ims]; cols=1 if w>1000 else 2; rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
S=Image.new('RGB',(w*cols,sum(r[0].height for r in rows))); y=0
for r in rows:
    for j,i in enumerate(r): S.paste(i,(j*w,y))
    y+=r[0].height
S.save(out,quality=88)
