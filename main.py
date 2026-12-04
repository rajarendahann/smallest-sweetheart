import json,re,os,glob
W=lambda t:re.findall(r'[0-9A-Za-z\u00c0-\u024f]+',t)
N=lambda w:w!="I"and bool(w and w[0].isupper())
for p in glob.glob('/input/*.in'):
 d=json.load(open(p,encoding='utf-8'));n,m,h,g=d['name'],d['mood'],d['history'],d['message']
 mw={w.lower() for w in W(g) if len(w)>=3};mn=[w for w in W(g) if N(w)];bn=[]
 for l in h:
  if l.startswith("user: "):
   lw=W(l[6:])
   if any(w.lower() in mw for w in lw if len(w)>=3):
    for w in lw:
     if N(w) and w not in bn:bn.append(w)
 mwrd={"happy":"glad","sad":"hug","tired":"rest","anxious":"calm","angry":"vent","excited":"hype","lonely":"friend","bored":"game"}.get(m,"glad")
 pref=f"Oh {' and '.join(bn)}! " if bn else ""
 r=f"{pref}{n}, I am so {mwrd} to see you. (turn {len(h)})"
 if len(r)>400:r=r[:397]+"..."
 R,s=[],set()
 for x in mn:
  if x not in s:R.append(f"met {x}");s.add(x)
 R=R[:10]or[f"name is {n}"]
 os.makedirs('/output',exist_ok=True)
 json.dump({"reply":r,"remember":R},open(os.path.join('/output',os.path.basename(p).replace('.in','.out')),'w',encoding='utf-8'),ensure_ascii=False)
