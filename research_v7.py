"""Read-only reference inventory. Cached third-party content is ignored by Git."""
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urldefrag
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import requests,json,hashlib,re,sys
R=Path(__file__).parent;D=R/'qa/reference-sites/v7';D.mkdir(parents=True,exist_ok=True)
BASES={'cc':'https://07-je-cc-love-personal-20260918.github.io/bible-reformed-overview-CCstudy/','grok':'https://07-je-grok-love-personal-20260928.github.io/whole-bible-study-continental-GROKstudy/'}
def fetch(u):
 try:
  r=requests.get(u,timeout=(8,40));r.raise_for_status();r.encoding='utf8';return u,r.text,None
 except Exception as e:return u,'',str(e)
for key,base in BASES.items():
 if len(sys.argv)>1 and key!=sys.argv[1]:continue
 folder=D/key;folder.mkdir(exist_ok=True);queue={base+'index.html'};seen=set();rows=[];assets={}
 if key=='cc':
  queue.update(base+name for name in ['overview.html','maps.html','gospels.html','acts.html','compare.html','kings.html','creeds.html','stats.html','classic.html'])
 while queue and len(seen)<1000:
  batch=sorted(queue-seen)[:40];queue-=set(batch)
  if not batch:break
  with ThreadPoolExecutor(max_workers=6)as ex:results=list(ex.map(fetch,batch))
  for u,html,error in results:
   seen.add(u);filename=urlsplit(u).path.removeprefix(urlsplit(base).path).replace('/','__')or'index.html'
   if error:rows.append({'url':u,'error':error});continue
   (folder/filename).write_text(html,encoding='utf8');s=BeautifulSoup(html,'html.parser')
   headings=[e.get_text(' ',strip=True)for e in s.select('h1,h2,h3,h4')]
   for a in s.select('a[href]'):
    target=urldefrag(urljoin(u,a['href']))[0]
    if target.startswith(base)and urlsplit(target).path.endswith('.html'):queue.add(target)
   for a in s.select('script[src],link[rel=stylesheet]'):
    target=urljoin(u,a.get('src',a.get('href','')))
    if target.startswith(base):assets[target]=None
   main=s.select_one('main')or s.body or s
   for el in list(main.select('script,style,nav,aside,footer')):el.decompose()
   text=main.get_text('\n',strip=True);(folder/(filename+'.txt')).write_text(text,encoding='utf8')
   rows.append({'url':u,'file':filename,'bytes':len(html.encode()),'text_characters':len(text),'headings':headings,'sha256':hashlib.sha256(html.encode()).hexdigest()})
 with ThreadPoolExecutor(max_workers=6)as ex:results=list(ex.map(fetch,assets))
 for u,text,error in results:
  name=urlsplit(u).path.removeprefix(urlsplit(base).path).replace('/','__');(folder/name).write_text(text,encoding='utf8');assets[u]={'file':name,'characters':len(text),'error':error}
 manifest={'base':base,'pages':rows,'assets':assets,'pending_pages':sorted(queue-seen),'method':'All same-prefix HTML links recursively retrieved; linked CSS/JS inspected separately. No remote writes. No claim to read external linked books or whole CCI website.'}
 (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps({'site':key,'pages':len(rows),'text_characters':sum(r.get('text_characters',0)for r in rows),'assets':len(assets),'errors':[r for r in rows if r.get('error')],'pending':len(queue-seen)},ensure_ascii=True),flush=True)
