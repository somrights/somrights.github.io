#!/usr/bin/env python3
# python3 build.py <articles.jsonl | index.html> <template.txt> <outdir>   (index.html: reuse the stories already on the site)
#   settings in site.json next to this file
import sys,json,re,html,os,shutil,datetime,zoneinfo,base64
from urllib.parse import quote
src,tpl,out=sys.argv[1:4];HERE=os.path.dirname(os.path.abspath(__file__));CF=json.load(open(HERE+'/site.json'));B=CF['base'].rstrip('/')+'/'
e=lambda x:html.escape(str(x),quote=True);TZ=zoneinfo.ZoneInfo('Europe/Zurich');t=open(tpl,encoding='utf-8').read()
LCSS='header .b i{position:relative}header .b i::before{content:"";position:absolute;inset:-5px;border-radius:50%;background:conic-gradient(#fff0 0 55%,#ffffff80 80%,#fff 99%,#fff0);-webkit-mask:radial-gradient(closest-side,#0000 calc(100% - 3.5px),#000 calc(100% - 3px));mask:radial-gradient(closest-side,#0000 calc(100% - 3.5px),#000 calc(100% - 3px))}@media(prefers-reduced-motion:no-preference){header .b i::before{animation:rng 2.8s linear infinite}}@keyframes rng{to{transform:rotate(360deg)}}'
def js(name,close):
    i=t.index('const '+name+'=')+len('const '+name+'=');return json.JSONDecoder().raw_decode(re.sub(r',\s*}$','}',t[i:]) if 0 else t[i:])[0]
def ph():
    i=t.index('const PH={')+9;s=t[i:t.index('\n',i)].rstrip().rstrip(';');return json.loads(re.sub(r',\s*}$','}',s))
PH=ph();GL=js('GL',']')
A=[];CATS=('news','rights','sports','business','technology','health','environment','social','community','opinion')
def onsite(f):
    if not os.path.isfile(f): return [],{}
    h=open(f,encoding='utf-8').read();D=json.JSONDecoder();q=lambda m:D.raw_decode(h[h.index(m)+len(m):])[0]
    return (q('\narts='),q('const PU=')) if 'const PU=' in h else ([],{})
OLD,OPU=onsite(os.path.join(out,'index.html'))
if src.endswith('.html'):
    a,u=onsite(src);rows=[{'id':d['id'],'data':dict(d,slug={k:v[3:-5] for k,v in u[d['id']].items()})} for d in a if not d['id'].startswith('own-')]
else: rows=[json.loads(l) for l in open(src,encoding='utf-8') if l.strip()]
_h=os.path.join(out,'warar','.qarsoon.txt');HID=set(open(_h,encoding='utf-8').read().split()) if os.path.isfile(_h) else set()   # stories the owner removed in /admin
N0=len(rows);rows=[x for x in rows if x['id'] not in HID]
for x in rows:
    d=dict(x['data']);d['id']=x['id'];d['media']=[]
    assert d.get('date') and d.get('cat') in CATS,d['id']
    for k in('title','body','why','slug'):
        if isinstance(d.get(k),dict): d[k]={a:b for a,b in d[k].items() if a in('so','en')}
    assert d.get('srcs') or d['cat']=='opinion','no source: '+d['id']
    # documents shown inside the text, no caption: docs=[{"f":"file in /dukumenti/","so":alt text,"en":alt text,"after":number of paragraphs before it}]
    d['dh']={str(q['after']):f'<figure class="mf"><a href="/dukumenti/{quote(q["f"])}" target="_blank"><img src="/dukumenti/{quote(q["f"])}" alt="{e(q["so"])}" loading="lazy" style="max-height:none;aspect-ratio:auto;border:1px solid #c9c3b7;border-radius:4px"></a></figure>' for q in d.get('docs') or [] if 'f' in q}
    # news pictures inside the text, with caption and link: docs=[{"u":picture address,"to":page,"so":caption,"en":caption,"after":n}]
    d['dh'].update({str(q['after'])+l:f'<figure class="mf"><a href="{e(q["to"])}" target="_blank" rel="noopener"><img src="{e(q["u"])}" alt="" loading="lazy" referrerpolicy="no-referrer"></a><figcaption>{e(q[l])}</figcaption></figure>' for q in d.get('docs') or [] if 'u' in q for l in('so','en')})
    if not d['dh']: del d['dh']
    A.append(d)
DBN=N0;assert DBN,'no articles';OWN={}
def media(fl,MD):
    r=''
    for n,lab in fl:
        x=re.search(r'\.(\w+)$',n);x=x.group(1).lower() if x else ''
        if not re.fullmatch(r'[\w.-]+',n) or not os.path.isfile(os.path.join(MD,n)): print('fayl lama helin:',n);continue
        u='/warar/media/'+n;c=f'<figcaption>{e(lab)}</figcaption>' if lab else ''
        if x in('jpg','jpeg','png','webp','gif'): r+=f'<figure class="mf"><img loading="lazy" src="{u}" alt="{e(lab)}">{c}</figure>'
        elif x in('mp4','mov','m4v','webm'): r+=f'<figure class="mf"><video controls playsinline preload="metadata" src="{u}"></video>{c}</figure>'
        elif x in('mp3','m4a','wav','aac','ogg'): r+=f'<figure class="mf"><audio controls preload="none" src="{u}"></audio>{c}</figure>'
        elif x in('pdf','doc','docx','xls','xlsx','ppt','pptx'): r+=f'<p class="mf"><a href="{u}" target="_blank" rel="noopener">📄 {e(lab or n)} ({x.upper()})</a></p>'
    return r
MCSS='.mf{margin:22px 0}.mf img,.mf video{display:block;width:100%;height:auto;max-height:80vh;object-fit:contain;border-radius:10px;background:#111}.mf audio{width:100%}.mf figcaption{font-size:14px;margin-top:6px}.mf a{font-weight:700}'
def slug(d,l):
    s=(d.get('slug') or {}).get(l) or d['id'];return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
USED={slug(d,'so') for d in A}|{'index'}
# stories the owner writes in warar/ (see warar/README.md); one bad file never stops the site
def own():
    F=os.path.join(out,'warar');was={d['id']:d['date'] for d in OLD}
    K={v.lower():k for k,v in dict(news='warar',rights='xuquuq',social='social media',sports='ciyaaraha',business='ganacsi',health='caafimaad',environment='deegaan',technology='tiknoolajiyad',community='bulsho',opinion='aragti').items()}
    for n in sorted(os.listdir(F)) if os.path.isdir(F) else []:
        if os.path.isdir(os.path.join(F,n)) or n.lower().startswith(('readme','.')) or re.search(r'\.(jpe?g|png|webp|heic|gif)$',n,re.I): continue
        try:
            s=open(os.path.join(F,n),encoding='utf-8-sig').read().replace('\r','');H={};FL=[];L=s.split('\n')
            while L and (not L[0].strip() or re.match(r'\s*(CINWAAN|QAYB|SAWIR|QORAAL SAWIR|QORE|FAYL)\s*:',L[0],re.I)):
                z=L.pop(0)
                if z.strip(): a,b=z.split(':',1);H[a.strip().upper()]=b.strip()
                if z.strip() and a.strip().upper()=='FAYL': FL.append([y.strip() for y in (b+'|').split('|')[:2]])
            b='\n'.join(L).strip();T=H.get('CINWAAN','')
            if not T or len(b)<20 or 'WARKAAGA HALKAN' in b: print('SKIPPED warar/'+n+': cinwaan ama qoraal ayaa ka maqan');continue
            fl=FL;MD=os.path.join(F,'media')
            k=re.sub(r'[^a-z0-9]+','-',re.sub(r'\.\w+$','',n).lower()).strip('-') or 'war';i='own-'+k
            c=H.get('QAYB','').lower();c=K.get(c,c if c in CATS else 'community');P=None
            if H.get('SAWIR'):
                f=next((x for x in os.listdir(F) if x.lower()==H['SAWIR'].lower()),None)
                if f: P=os.path.join(F,f)
                elif os.path.isfile(os.path.join(MD,os.path.basename(H['SAWIR']))): P=os.path.join(MD,os.path.basename(H['SAWIR']))
                else: print('warar/'+n+': sawirka lama helin: '+H['SAWIR'])
            cap=H.get('QORAAL SAWIR') or T;OWN[i]=(P,cap)
            sl=k
            while sl in USED: sl+='-2'
            USED.add(sl);A.append(dict(id=i,title={'so':T},body={'so':b},slug={'so':sl},why={},cat=c,date=was.get(i) or int(datetime.datetime.now().timestamp()*1000),updated=0,focus=True,brief=False,by=H.get('QORE',''),link='',media=[],srcs=[],photo=i,flh=media(fl,MD)))
            # English translation added later by Claude: warar/en/<same file name>, title on the first line, then the text
            g=os.path.join(F,'en',n)
            if os.path.isfile(g):
                z=open(g,encoding='utf-8').read().strip().split('\n',1)
                if len(z)==2 and z[1].strip(): A[-1]['title']['en']=z[0].strip();A[-1]['body']['en']=z[1].strip();A[-1]['slug']['en']=sl+'-en'
        except Exception as x: print('SKIPPED warar/'+n+':',x)
own()
A.sort(key=lambda d:-d['date']);assert A,'no articles'
seen=set()
for d in A:
    d['p']={}
    for l in('so','en'):
        if d['title'].get(l) and d['body'].get(l):
            n=f'{l}/{slug(d,l)}.html';assert n not in seen,'duplicate '+n;seen.add(n);d['p'][l]=n
for x in('so','en','img'): shutil.rmtree(os.path.join(out,x),ignore_errors=True);os.makedirs(os.path.join(out,x))
W=lambda n,s:open(os.path.join(out,n),'w',encoding='utf-8').write(s)
# supplied portraits become ordinary files
for k,p in PH.items():
    m=re.match(r'data:image/(\w+);base64,(.+)',p[0],re.S)
    if m:
        from PIL import Image;import io
        fn=f'img/{k}.jpg';Image.open(io.BytesIO(base64.b64decode(m[2]))).convert('RGB').save(os.path.join(out,fn),'JPEG',quality=82,optimize=True,progressive=True);t=t.replace(p[0],'/'+fn);p[0]='/'+fn
for i,(P,cap) in OWN.items():
    fn=f'img/{i}.jpg'
    try:
        from PIL import Image,ImageOps
        try: import pillow_heif;pillow_heif.register_heif_opener()
        except ImportError: pass
        m=ImageOps.exif_transpose(Image.open(P or os.path.join(out,'og.png'))).convert('RGB')
    except Exception as x: print('sawirka',P,'lama furin:',x);m=Image.open(os.path.join(out,'og.png')).convert('RGB');P=None
    m.thumbnail((1400,1400));m.save(os.path.join(out,fn),'JPEG',quality=82,optimize=True,progressive=True)
    PH[i]=['/'+fn,cap if P else 'Som Rights',cap if P else 'Som Rights'];t=t.replace('const PH={','const PH={'+json.dumps(i)+':'+json.dumps(PH[i],ensure_ascii=False).replace('</','<\\/')+',',1)
PD=dict(social='taleefan',technology='server',health='daawo',sports='garoonka',environment='shabeelle',community='bakaaraha',business='dekedda',rights='qm')
def pic(d):
    p=d.get('pic')
    if isinstance(p,list) and len(p)==6 and all(isinstance(x,str) and x for x in p) and re.match(r'https://creativecommons\.org/[\w./-]+$',p[5]): return p
    k=d.get('photo') if d.get('photo') in PH else PD.get(d['cat']) or ('muqdisho' if d.get('focus') else 'qm');return PH[k]
# official US military pictures (public domain) come from DVIDS: pic[0] is the full picture address
DV='https://d1ldvf68ux039x.cloudfront.net/thumbs/'
def dvl(u): return 'https://www.dvidshub.net/image/'+re.search(r'/(\d{6,})/',u)[1]
def img(p,w): return p[0] if p[0].startswith(('/img/',DV)) else 'https://commons.wikimedia.org/wiki/Special:FilePath/'+quote(p[0])+f'?width={w}'
full=lambda u:B[:-1]+u if u.startswith('/') else u
# rule set by the site's owner, 24 Dec 2026: never the same picture on two stories
_u={}
for d in A: _u.setdefault(pic(d)[0],[]).append(d['id'])
_u={k:v for k,v in _u.items() if len(v)>1}
if _u: sys.exit('STOP: the same picture is on more than one story. Give each its own "pic", then build again:\n'+'\n'.join(k+' -> '+', '.join(v) for k,v in _u.items()))
# rule set by the site's owner, 25 Dec 2026: never the same news twice. A new development gets its own page and goes on top, the earlier story keeps its page
_w=lambda d:set(re.findall(r'[a-z]{4,}',(d['title'].get('en') or '').lower()))-set('somali somalia somalis from with that what more than says after over their mogadishu december about this into have'.split())
_s0=lambda d:{x['u'].rstrip('/') for x in d.get('srcs') or [] if x.get('u')}
_k={}
for d in A:
    for u in _s0(d): _k[u]=_k.get(u,0)+1
_s=lambda d:{u for u in _s0(d) if _k[u]<3}   # a round-up used by many stories proves nothing
_n=[d for d in A if not d['id'].startswith('own-')];_t=[]
for i,x in enumerate(_n):
    for y in _n[i+1:]:
        c=_w(x)&_w(y)
        if (len(c)>=2 and _s(x)&_s(y)) or (len(c)>=3 and len(c)>=.5*min(len(_w(x)),len(_w(y)))): _t.append(x['id']+' = '+y['id'])
if _t: print('CHECK: these pairs are about the same event. Fine if the later one reports something new, wrong if it repeats the same news:\n'+'\n'.join(_t))
def vb(d,l):   # button to the video at its original page
    k=d.get('link') or ''
    return f'<p><a href="{e(k)}" target="_blank" rel="noopener" style="display:inline-block;background:#b8001c;color:#fff;font-weight:700;padding:14px 20px;border-radius:10px;text-decoration:none">▶ {"Daawo muuqaalka" if l=="so" else "Watch the video"}{" (Facebook)" if "facebook.com/" in k else ""}</a></p>' if k.startswith('https://') else ''
LOGO=re.search(r"STAR='(.*?)';",t).group(1);ICO=re.search(r'<link rel="icon"[^>]*>',t).group(0)
MS='Jannaayo Febraayo Maarso Abriil Maajo Juun Luulyo Agoosto Sebtembar Oktoobar Nofembar Desembar'.split();ME='January February March April May June July August September October November December'.split()
C=dict(so=dict(news='Warar',rights='Xuquuq',social='Social Media',sports='Ciyaaraha',business='Ganacsi',health='Caafimaad',environment='Deegaan',technology='Tiknoolajiyad',community='Bulsho',opinion='Aragti'),en=dict(news='News',rights='Rights',social='Social Media',sports='Sports',business='Business',health='Health',environment='Environment',technology='Technology',community='Community',opinion='Opinion'))
X=dict(so=dict(home='Bogga hore',by='Waxaa diyaarisay Som Rights',pub='La daabacay',fp='Sawir hore',cr='Sawirka',perm='Sawirka waxaa loo isticmaalay oggolaansho',cp='Nuqul link-ga',cpd='Waa la nuqulay ✓',gl='Sharaxaadda erayada',more='Warar kale',why='Maxay Soomaalida u khusaysaa?',all='Dhammaan wararka',ot='Read in English',ct='Nala soo xiriir'),en=dict(home='Home',by='Prepared by Som Rights',pub='Published',fp='File photo',cr='Photo',perm='Photo used with permission',cp='Copy link',cpd='Copied ✓',gl='What the words mean',more='More stories',why='Why it matters to Somalis',all='All stories',ot='Af Soomaali ku akhri',ct='Contact'))
def day(ms,l,tm=True):
    x=datetime.datetime.fromtimestamp(ms/1000,TZ);return f"{x.day} {(MS if l=='so' else ME)[x.month-1]} {x.year}"+(x.strftime(', %H:%M') if tm else '')
NH=re.compile(r'[.,;:]$|^\d+\. |\d:\d\d')
NDR={k:re.compile(v) for k,v in re.findall(r'(en|so|h):/(.*?)/(?=[,}])',re.search(r'const NDR=(.*);\n',t).group(1))};assert len(NDR)==3   # same rule as in the template
def body(d,l):
    r=''
    for i,p in enumerate(q for q in re.split(r'\n\s*\n',d['body'][l].strip()) if q.strip()):
        k=p.find('\n')
        hd=''
        if 0<k<90 and not NH.search(p[:k]):   # few subheadings: kept only where the text needs them
            hh=p[:k];p=p[k+1:];nd=bool(NDR[l].match(p))
            if '\n' in p or p.rstrip().endswith(':') or NDR['h'].match(hh) or nd: hd=f'<b>{e(hh)}</b>'+(' ' if nd and hh.endswith('?') and '\n' not in p and not p.rstrip().endswith(':') and not NDR['h'].match(hh) else '<br>')
        r+='<p>'+hd+'<br>'.join(e(y) for y in p.split('\n'))+'</p>'
        if i==0 and d.get('stats'): r+='<div class="st">'+''.join(f"<div><b>{e(s.get('n_en') if l=='en' and s.get('n_en') else s['n'])}</b><span>{e(s.get(l,''))}</span></div>" for s in d['stats'])+'</div>'
        r+=((d.get('dh') or {}).get(str(i+1)+l) or (d.get('dh') or {}).get(str(i+1),''))
    q=(d.get('steps') or {}).get(l)
    if q: r+=f"<aside class=\"gl\"><h2>{e((d['steps'].get('t') or {}).get(l,''))}</h2><ol>"+''.join(f'<li>{e(x)}</li>' for x in q)+'</ol></aside>'
    return r
def glo(d,l):
    if d['cat']=='opinion': return ''
    x=0 if l=='so' else 1;b=' '+d['title'][l]+' '+d['body'][l]+' ';f=[]
    for g in GL:
        m=re.search(r'(?:^|[^A-Za-z])'+re.escape(g[x])+r'(?![A-Za-z])',b)
        if m:f.append((m.start(),g))
    f=[g for _,g in sorted(f,key=lambda z:z[0])[:7]]
    return f'<aside class="gl"><h2>{X[l]["gl"]}</h2><dl>'+''.join(f'<dt>{e(g[x][0].upper()+g[x][1:])}</dt><dd>{e(g[x+2])}</dd>' for g in f)+'</dl></aside>' if f else ''
CSS='''*{box-sizing:border-box}body{margin:0;font:17px/1.55 "Libre Franklin",Arial,sans-serif;color:#0e1116;background:#fff}a{color:#0a5cb0}header{background:#b8001c;position:sticky;top:0;z-index:5}header div{max-width:760px;margin:auto;padding:9px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px}header a{color:#fff;text-decoration:none;font-size:15px;font-weight:700;min-height:44px;display:inline-flex;align-items:center}header a.b{gap:10px;font:800 24px "Source Serif 4",Georgia,serif}header i{display:grid;place-items:center;width:42px;height:42px;border-radius:50%;background:#fff}header svg{height:28px}main{max-width:760px;margin:auto;padding:20px 16px 48px}.k{display:inline-block;background:#b8001c;color:#fff;font-size:14px;font-weight:700;padding:5px 11px;text-decoration:none}h1{font:700 clamp(26px,6.6vw,40px)/1.2 "Libre Franklin",Arial,sans-serif;margin:14px 0 12px;text-wrap:balance;text-align:center}main>.k{display:table;margin:0 auto;border-radius:4px;text-transform:uppercase}.m{font-size:14.5px;line-height:1.6;text-align:center;color:#5b6068}.m b{color:#0e1116}figure{margin:20px 0}figure img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:10px;background:#efe9df}figure img.em{aspect-ratio:5/4;object-position:50% 0}figcaption{font-size:14px;line-height:1.5;color:#5b6068;margin-top:8px}article h2,.r h2{font-size:18px;line-height:1.3;margin:28px 0 2px}article h2+p{margin-top:4px}.st{margin:20px 0;border-left:4px solid #b8001c;padding-left:14px}.st div{padding:3px 0}.st b{margin-right:5px}.gl{background:#f0eae0;border-radius:10px;padding:16px 18px;margin:30px 0}.gl h2{margin:0 0 6px;font:700 17px "Libre Franklin",Arial,sans-serif}.gl dl{margin:0}.gl dt{font-weight:700;margin-top:10px}.gl dd{margin:0;font-size:16.5px;line-height:1.5}.s{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0}.s a,.s button{min-height:46px;padding:10px 16px;border:1.5px solid #c9c3b7;border-radius:8px;font:700 15.5px "Libre Franklin",Arial,sans-serif;color:#0e1116;background:none;text-decoration:none;display:inline-flex;align-items:center;cursor:pointer}.s a.w{background:#b8001c;border-color:#b8001c;color:#fff}.r a.c{display:grid;grid-template-columns:1fr 32%;gap:14px;align-items:center;padding:16px 0;border-top:1px solid #d9d4ca;color:inherit;text-decoration:none;font:700 16px/1.32 "Libre Franklin",Arial,sans-serif}.r img{width:100%;aspect-ratio:5/4;object-fit:cover;object-position:50% 20%;border-radius:8px;background:#efe9df}.r small{display:block;font:400 14px "Libre Franklin",Arial,sans-serif;color:#5b6068;margin-top:6px}footer{background:#17181a;color:#c3c5c9;padding:28px 16px;font-size:15px}footer div{max-width:760px;margin:auto}footer a{color:#fff;margin-right:18px;display:inline-block;padding:6px 0}a:focus-visible,button:focus-visible{outline:3px solid #0a5cb0;outline-offset:2px}'''
NO='<meta name="robots" content="noindex">' if CF.get('noindex') else ''
FONT='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;700&family=Source+Serif+4:opsz,wght@8..60,700;8..60,800&display=swap">'
def page(l,title,desc,url,head,main,alt=''):
    return f'<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} – Som Rights</title><meta name="description" content="{e(desc)}">{NO}<link rel="canonical" href="{e(url)}">{ICO}{head}{FONT}<style>{CSS}{MCSS}{LCSS}</style></head><body><header><div><a class="b" href="/"><i>{LOGO}</i><span>Som Rights</span></a>{alt}</div></header><main>{main}</main><footer><div><p><a href="/">{X[l]["home"]}</a><a href="/{l}/">{X[l]["all"]}</a><a href="/{"so/shaqooyin" if l=="so" else "en/jobs"}/">{"Shaqooyin" if l=="so" else "Jobs"}</a><a href="/#help">Help</a><a href="mailto:Somrights.contact@gmail.com">{X[l]["ct"]}</a></p><p>© 2026 Som Rights Media. All rights reserved.</p></div></footer><script src="/fireworks.js" defer></script></body></html>'
card=lambda d,l:f'<a class="c" href="/{d["p"][l]}"><span>{e(d["title"][l])}<small>{C[l][d["cat"]]} · {day(d["date"],l,False)}</small></span><img loading="lazy" referrerpolicy="no-referrer" alt="" src="{e(img(pic(d),400))}"></a>'
for n,d in enumerate(A):
    for l,pn in d['p'].items():
        T=d['title'][l];u=B+pn;p=pic(d);own=p[0].startswith('/img/');im=full(img(p,1200));o='en' if l=='en' else 'so';cap=p[1 if l=='so' else 2]
        x=re.sub(r'\s+',' ',d['body'][l]).strip();desc=x[:155].rsplit(' ',1)[0]+'…' if len(x)>155 else x
        iso=lambda ms:datetime.datetime.fromtimestamp(ms/1000,TZ).isoformat()
        ld={'@context':'https://schema.org','@type':'NewsArticle','headline':T[:110],'datePublished':iso(d['date']),'dateModified':iso(d.get('updated') or d['date']),'inLanguage':l,'mainEntityOfPage':u,'image':[im],'author':{'@type':'Organization','name':'Som Rights','url':B},'publisher':{'@type':'Organization','name':'Som Rights','url':B}}
        head=f'<meta property="og:type" content="article"><meta property="og:site_name" content="Som Rights"><meta property="og:title" content="{e(T)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(u)}"><meta property="og:image" content="{e(im)}"><meta property="og:locale" content="{"so_SO" if l=="so" else "en_GB"}"><meta name="twitter:card" content="summary_large_image">'+''.join(f'<link rel="alternate" hreflang="{a}" href="{e(B+b)}">' for a,b in d['p'].items())+'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace('<','\\u003c')+'</script>'
        cr=e(cap)+'. '+(('' if d['id'] in OWN or p[0].startswith('/img/d-') else X[l]['perm']+'.') if own else f'{X[l]["cr"]}: <a href="{dvl(p[0])}" rel="noopener">{e(p[3])}</a> / DVIDS, <a href="{e(p[5])}" rel="noopener">{e(p[4])}</a>' if p[0].startswith(DV) else f'{X[l]["cr"]}: <a href="https://commons.wikimedia.org/wiki/File:{quote(p[0].replace(" ","_"))}" rel="noopener">{e(p[3])}</a> / Wikimedia Commons, <a href="{e(p[5])}" rel="noopener">{e(p[4])}</a>')
        why=(d.get('why') or {}).get(l);rel=[a for a in A if a is not d and l in a['p'] and a['cat']==d['cat']][:2];rel+=[a for a in A if a is not d and l in a['p'] and a not in rel][:4-len(rel)]
        ol='en' if l=='so' else 'so';alt=f'<a href="/{d["p"][ol]}" hreflang="{ol}" lang="{ol}">{"English" if ol=="en" else "Somali"}</a>' if ol in d['p'] else ''
        main=f'<a class="k" href="/#cat-{d["cat"]}">{C[l][d["cat"]]}</a><h1>{e(T)}</h1><div class="m"><b>{(("Waxaa qoray " if l=="so" else "By ")+e(d["by"]) if d["id"] in OWN else e(d["by"])) if (d["cat"]=="opinion" or d["id"] in OWN) and d.get("by") else X[l]["by"]}</b><br>{X[l]["pub"]}: {day(d["date"],l)}</div><figure><img{" class=em" if own else ""} referrerpolicy="no-referrer" src="{e(img(p,960))}" alt="{e(cap)}"><figcaption>{"" if own or p[0].startswith(DV) else X[l]["fp"]+": "}{cr}</figcaption></figure><article>{body(d,l)}{"<p>"+e(why)+"</p>" if why else ""}{vb(d,l)}{d.get("flh","")}{glo(d,l)}</article><div class="s"><a class="w" target="_blank" rel="noopener" href="https://wa.me/?text={quote(T+chr(10)+u)}">WhatsApp</a><a target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={quote(u,safe="")}">Facebook</a><button type="button" id="cp">{X[l]["cp"]}</button></div><section class="r"><h2>{X[l]["more"]}</h2>{"".join(card(a,l) for a in rel)}</section><script>document.getElementById("cp").onclick=async e=>{{const u={json.dumps(u)};try{{await navigator.clipboard.writeText(u);e.target.textContent={json.dumps(X[l]["cpd"],ensure_ascii=False)}}}catch{{prompt("",u)}}}}</script>'
        W(pn,page(l,T,desc,u,head,main,alt))
for l in('so','en'):
    L=[d for d in A if l in d['p']];ti=X[l]['all'];ol='en' if l=='so' else 'so'
    W(l+'/index.html',page(l,ti,'Som Rights – '+ti,B+l+'/',f'<meta property="og:title" content="{ti} – Som Rights"><meta property="og:url" content="{B+l}/">',f'<h1>{ti}</h1><section class="r">{"".join(card(d,l) for d in L)}</section>',f'<a href="/{ol}/" lang="{ol}">{"English" if ol=="en" else "Somali"}</a>'))
# main page
P={d['id']:d['p'] for d in A};J=[{k:v for k,v in d.items() if k not in('p','slug')} for d in A]
esc=lambda o:json.dumps(o,ensure_ascii=False).replace('</','<\\/').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
assert t.count('/*ARTS*/[]')==1;h=t.replace('/*ARTS*/[]',esc(J))
def one(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:70]);h=h.replace(a,b)
h=h.replace(".startsWith('data:image/')",".startsWith('/img/')").replace(".startsWith('data:')",".startsWith('/img/')")
one("location.origin+location.pathname+'#'+a.id)}\">","purl(a,l))}\">");one("const u=location.origin+location.pathname+'#'+a.id;","const u=purl(a,l);")
one("const phu=(k,w)=>","const PU="+esc(P)+f";const purl=(a,l)=>{json.dumps(B)}+((PU[a.id]||{{}})[l]||'#'+a.id);window.SRU=PU;\nconst phu=(k,w)=>")
one('<button type="button" id="cp">','<a target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(purl(a,l))}">Facebook</a><button type="button" id="cp">')
h=h.replace('<link rel="canonical" href="https://somrights.org/">',f'<link rel="canonical" href="{B}">{NO}<link rel="alternate" type="text/html" href="/so/"><meta property="og:image" content="{B}og.png">').replace('<meta property="og:url" content="https://somrights.org/">',f'<meta property="og:url" content="{B}">')
one("<figcaption>${esc(p[lang==='so'?1:2])}. ${lang==='so'?'Sawirka waxaa loo isticmaalay oggolaansho':'Photo used with permission'}.</figcaption>","<figcaption>${esc(p[lang==='so'?1:2])}.${/^(own|d)-/.test(String(k))?'':lang==='so'?' Sawirka waxaa loo isticmaalay oggolaansho.':' Photo used with permission.'}</figcaption>")
one('${stp(a,l)}${glo(a,l)}',"${stp(a,l)}${a.flh||''}${glo(a,l)}");h=h.replace('</style>',MCSS+'</style>',1)
one('isA=/^a-/.test(h)','isA=/^(a|own)-/.test(h)')
# Search engines only follow real addresses, so every story link on the front page gets its own page's address; a tap still opens it in place
LNK="""<script>(()=>{const q='a[href^="#a-"],a[href^="#own-"]',f=()=>{for(const x of document.querySelectorAll(q)){const k=x.getAttribute('href').slice(1),u=(window.SRU||{})[k],p=u&&(u[document.documentElement.lang]||u.so||u.en);if(p){x.dataset.k=k;x.setAttribute('href','/'+p)}}};f();new MutationObserver(f).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['href']});document.addEventListener('click',e=>{const x=e.target.closest&&e.target.closest('a[data-k]');if(!x||e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();location.hash=x.dataset.k})})()</script>"""
one('<span id="fl">','<span class="al"><a href="/so/">Dhammaan wararka</a> · <a href="/en/">All stories</a></span><span id="fl">')
i=h.rindex('</body>') if '</body>' in h else len(h);h=h[:i]+LNK+h[i:]
h=h.replace('</head>','<link rel="alternate" type="application/rss+xml" title="Som Rights" href="/so/rss.xml"><link rel="alternate" type="application/rss+xml" title="Som Rights (English)" href="/en/rss.xml"></head>',1)
W('index.html',h);W('.nojekyll','')
W('404.html',page('so','Boggan lama helin','Boggan lama helin',B,'<meta name="robots" content="noindex">','<h1>Boggan lama helin</h1><p>Page not found.</p><p><a href="/">Som Rights – Bogga hore / Home</a></p>'))
if os.path.isdir(os.path.join(out,'admin')): W('admin/liis.json',json.dumps([{'id':d['id'],'t':d['title'].get('so') or d['title'].get('en'),'u':'/'+next(iter(d['p'].values()))} for d in A if d['id'] not in OWN],ensure_ascii=False))
if os.path.isfile(os.path.join(out,'admin','index.html')): os.makedirs(os.path.join(out,'qor'),exist_ok=True);W('qor/index.html',open(os.path.join(out,'admin','index.html'),encoding='utf-8').read())   # the writers' page is the same file, it only sends drafts
# old addresses of stories merged into another one: "old.html new.html" per line
_o=os.path.join(out,'_src','weecin.txt')
for q in (open(_o,encoding='utf-8').read().split('\n') if os.path.isfile(_o) else []):
    if len(q.split())==2:
        o,n=q.split();assert o not in seen and n in seen,q
        W(o,f'<!doctype html><meta charset="utf-8"><title>Som Rights</title><link rel="canonical" href="{B+n}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/{n}"><a href="/{n}">Som Rights</a>')
sys.path.insert(0,HERE);import shaqo   # the jobs section
JU,JD=shaqo.dhis(globals(),bool(os.environ.get('SR_JOBS_PREVIEW')))
W('robots.txt',f'User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /qor/\nSitemap: {B}sitemap.xml\nSitemap: {B}sitemap-news.xml\n')
dt=lambda ms:datetime.datetime.fromtimestamp(ms/1000,TZ).strftime('%Y-%m-%d')
W('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(B+u)}</loc><lastmod>{m}</lastmod></url>' for u,m in [('',dt(A[0]['date'])),('so/',dt(A[0]['date'])),('en/',dt(A[0]['date']))]+[(u,JD) for u in JU]+[(p,dt(d.get('updated') or d['date'])) for d in A for p in d['p'].values()])+'</urlset>\n')
# Google News sitemap (stories of the last two days) and RSS feeds
_n=max(d['date'] for d in A);_iso=lambda ms:datetime.datetime.fromtimestamp(ms/1000,TZ).isoformat(timespec='seconds')
W('sitemap-news.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">'+''.join(f'<url><loc>{e(B+p)}</loc><news:news><news:publication><news:name>Som Rights</news:name><news:language>{l}</news:language></news:publication><news:publication_date>{_iso(d["date"])}</news:publication_date><news:title>{e(d["title"][l])}</news:title></news:news></url>' for d in A if _n-d['date']<=172800000 for l,p in d['p'].items() if d['title'].get(l))+'</urlset>\n')
from email.utils import format_datetime as _fd
for l,t in(('so','Som Rights'),('en','Som Rights (English)')):
    W(l+'/rss.xml',f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{t}</title><link>{B}{l}/</link><description>War sugan, cod xor ah. True news, free voice.</description><language>{l}</language>'+''.join(f'<item><title>{e(d["title"][l])}</title><link>{e(B+d["p"][l])}</link><guid>{e(B+d["p"][l])}</guid><pubDate>{_fd(datetime.datetime.fromtimestamp(d["date"]/1000,TZ))}</pubDate></item>' for d in A[:40] if l in d['p'] and d['title'].get(l))+'</channel></rss>\n')
print(DBN,'articles,',len(seen),'story pages, index',round(len(h.encode())/1024,1),'KB')
if OWN: print('plus',len(OWN),'own stories from warar/')
