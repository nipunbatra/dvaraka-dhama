"""Clean the collected Devanagari, transliterate it, and check it letter for letter against the IAST text.
in: data/verses_verified.json (collected, IAST cross-checked between two editions)  out: data/verses.json (used by the app)"""
import json,re,sys
SRC=json.load(open('data/verses_verified.json'))
FIX={'महेन्द्रयाण्या':'महेन्द्र्याण्या','द्वयष्ट':'द्व्यष्ट','रत्नकूतै':'रत्नकूटै','महामारकत स्थलै':'महामारकतस्थलै','ॐ':'ॐ','अव्ययंस्व':'अव्ययं स्व','हेतुभि:स्व':'हेतुभि: स्व'}
C=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह','k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h'.split()))
V=dict(zip('अआइईउऊऋॠएऐओऔ','a ā i ī u ū ṛ ṝ e ai o au'.split())); M=dict(zip('ािीुूृॄेैोौ','ā i ī u ū ṛ ṝ e ai o au'.split()))
def iast(s):
    o='';i=0
    while i<len(s):
        c=s[i]
        if c in C:
            o+=C[c]; n=s[i+1] if i+1<len(s) else ''
            if n in M: o+=M[n]; i+=1
            elif n=='्': i+=1
            else: o+='a'
        elif c in V: o+=V[c]
        elif c=='ं': o+='ṁ'
        elif c=='ः': o+='ḥ'
        elif c=='ऽ' or c in ' \n।॥-': pass
        else: print('unknown',repr(c),s); 
        i+=1
    return o
def clean(d):
    d=re.sub('[\u200b-\u200d\ufeff]','',d); 
    for a,b in FIX.items(): d=d.replace(a,b)
    d=d.replace(':','ः'); d=re.sub(r'\s*॥\s*[०-९]+\s*॥',' ॥',d); return d.strip()
norm=lambda t: re.sub(r"[^a-zāīūṛṝṁḥṅñṭḍṇśṣ]","",t.lower())
IFIX={'10.59.38-39':[('pārījātaṁ','pārijātaṁ')],'10.90.1-7':[('patnīnāṁ eka','patnīnām eka')],'10.50.50-53':[('ratna-kūtair','ratna-kūṭair')],'10.70.18':[('tatropavistaḥ','tatropaviṣṭaḥ')]}
bad=0; out={}
for k,v in SRC.items():
    d=clean(v['dev']); t=v['tr']
    for a,b in IFIX.get(k,[]): assert a in t,(k,a); t=t.replace(a,b)
    a,b=norm(iast(d)),norm(t)
    if a!=b:
        i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))); print('DIFF',k,'dev:',a[max(0,i-14):i+16],'| iast:',b[max(0,i-14):i+16]); bad+=1
    out[k]={'dev':d,'tr':t}
json.dump(out,open('data/verses.json','w'),ensure_ascii=False,indent=1); print(len(out),'passages,',bad,'with differences')
