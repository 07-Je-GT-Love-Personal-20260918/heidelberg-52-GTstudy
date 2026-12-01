"""Reading-first V5 overlay; sources remain character-identical."""
from pathlib import Path
from html import escape as E
import json,re,shutil
from bs4 import BeautifulSoup

REPO='https://github.com/07-Je-GT-Love-Personal-20260918/heidelberg-52-GTstudy'
MODES=['一屏图块','完整标题','三部结构','圣约脉络','关键词谱']
def icon(name):
 return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'
def memory_map(key,title,nodes,part='grace'):
 from scripture import Linker
 for n in nodes:
  for field,value in [('html',n['text']),('excerptHtml',n['text'][:35])]:
   parser=Linker();parser.feed('<main>'+E(value)+'</main>');n[field]=''.join(parser.out)[6:-7]
 payload=E(json.dumps({'title':title,'nodes':nodes,'part':part},ensure_ascii=False),quote=True)
 tabs=''.join(f'<button type="button" data-map-mode="{i}" role="tab" aria-selected="{str(i==0).lower()}" aria-controls="map-view-{key}" id="map-tab-{key}-{i}" tabindex="{0 if i==0 else -1}">{icon(["layers","book","shield","link","brain"][i])}{name}</button>'for i,name in enumerate(MODES))
 tiles=''
 for n in nodes:
  link=f'<a class="memory-day-link" href="{E(n["url"],quote=True)}">进入本课 →</a>' if n.get('url') else '' 
  tiles+=f'<details class="memory-node"><summary>{icon(n["icon"])}<b>{E(n["label"])}</b><small>{n["excerptHtml"]}</small></summary><p>{n["html"]}</p>{link}</details>'
 return f'<section class="memory-map-v5" id="memory-{key}" data-memory-map="{payload}" aria-label="{E(title)}图标记忆地图"><div class="memory-map-heading"><span>{icon("brain")}图标记忆地图</span><strong>{E(title)}</strong></div><div class="memory-map-tabs" role="tablist" aria-label="记忆图模式">{tabs}</div><div class="memory-map-view" role="tabpanel" tabindex="0" id="map-view-{key}" aria-labelledby="map-tab-{key}-0">{tiles}</div></section>'

def upgrade(root):
 out=root/'dist'
 lessons=[dict(zip(['n','title','q','bible','setting','argument','covenant','refs','application','memory','review'],l.split('|')))for l in (root/'content/lessons.txt').read_text(encoding='utf8').splitlines()if l]
 deep={d['day']:d for f in ['deep-1-26.json','deep-27-52.json']for d in json.loads((root/'content'/f).read_text(encoding='utf8'))}
 source_docs=json.loads((root/'content/fulltexts.json').read_text(encoding='utf8'))['documents']
 hc=next(d for d in source_docs if d['key']=='heidelberg')
 first_q={n:next(i for i,s in enumerate(hc['sections'],1)if s.get('lord_day')==n)for n in range(1,53)}
 snapshots={}
 atlas_routes={r['id']:r for r in json.loads((root/'content/atlas.json').read_text(encoding='utf8'))}
 for path in sorted(out.glob('*.html')):
  soup=BeautifulSoup(path.read_text(encoding='utf8'),'html.parser')
  main=soup.select_one('main')
  if not main:continue
  notes=[]
  # Editorial provenance moves; original scripture footnotes stay with original text.
  for el in list(main.select('.source-foot,.course-sources,.source-metrics')):
   if el.find_parent(class_='original-text'):continue
   notes.append(str(el));el.decompose()
  for el in list(main.select('.box-heading small')):
   if any(w in el.get_text()for w in ['正文','不变','CCI']):notes.append(str(el));el.decompose()
  for el in list(main.select('p.caption,figcaption')):
   if any(w in el.get_text()for w in ['仅调整排版','版权','来源：','底图：','Natural Earth','不代表古代','坐标近似','具体范围','附带PDF']):
    notes.append(str(el));el.decompose()
  source=main.select_one('#sources')
  if source:
   source.extract();notes.append(str(source))
  for lesson in main.select('.lesson[data-day]'):
   n=int(lesson['data-day']);l=lessons[n-1];x=deep[n]
   nodes=[{'icon':'spark','label':'核心命题','text':x['thesis']},{'icon':'book','label':'经文起点','text':l['bible']},{'icon':'arrow','label':'因果推演','text':' → '.join(x['chain'])},{'icon':'compare','label':'分清边界','text':x['distinction']['left']+' ≠ '+x['distinction']['right']+'。'+x['distinction']['boundary']},{'icon':'map','label':'历史文化','text':l['setting']},{'icon':'leaf','label':'感恩回应','text':l['application']}]
   heading=lesson.select_one('.lesson-heading');heading.insert_after(BeautifulSoup(memory_map(f'day-{n}',l['title'],nodes,'intro'if n==1 else 'misery'if n<5 else 'grace'if n<32 else 'thanks'),'html.parser'))
  # Add a compact map to each substantial top-level module.
  for section in list(main.select(':scope > .reading-section')):
   if section.select_one('.memory-map-v5') or section.get('id')=='lessons':continue
   h=section.find(['h1','h2']);paragraphs=[p.get_text(' ',strip=True)for p in section.select('p')if len(p.get_text(strip=True))>18 and not p.find_parent(class_='original-text')]
   if not h or not paragraphs:continue
   words=['阅读起点','内容关联','深入理解','继续回想'];icons=['question','arrow','compare','leaf']
   nodes=[{'label':words[i],'icon':icons[i],'text':text}for i,text in enumerate(paragraphs[:4])]
   route=atlas_routes.get(section.get('id','').removeprefix('atlas-')) if path.name=='atlas.html' else None
   if route:
    nodes=[{'label':'核心问题','icon':'question','text':route['question']},{'label':'故事线索','icon':'arrow','text':' → '.join(route['flow'])},{'label':'神学核心','icon':'cross','text':route['answer']},{'label':'文化与回应','icon':'leaf','text':'；'.join(p[0]+'：'+p[3]+'。'+p[6] for p in route['places'])}]
   key=section.get('id',f'module-{len(main.select(".memory-map-v5"))}')
   h.parent.insert_after(BeautifulSoup(memory_map(key,h.get_text(' ',strip=True),nodes),'html.parser')) if h.parent.get('class')==['section-title'] else h.insert_after(BeautifulSoup(memory_map(key,h.get_text(' ',strip=True),nodes),'html.parser'))
  if path.name in ('index.html','memory.html'):
   nodes=[{'label':f'{int(l["n"]):02} '+l['title'].split('：')[0][:7],'fullLabel':f'主日{l["n"]} · '+l['title'],'icon':'shield'if int(l['n'])<5 else 'cross'if int(l['n'])<32 else 'leaf','text':deep[int(l['n'])]['memory'],'url':f'day-{int(l["n"]):02}.html'}for l in lessons]
   atlas=BeautifulSoup(memory_map('all-days','52主日 · 一张图记住全书',nodes,'intro'),'html.parser')
   atlas.select_one('.memory-map-v5')['class'].append('course-memory-v5')
   first=main.select_one('.hero-v2')
   if first:first.insert_after(atlas)
   else:main.insert(0,atlas)
  # Per-page provenance is last in main, separate from primary reading.
  details=soup.new_tag('details',id='page-notes',attrs={'class':'page-notes-v5'})
  summary=soup.new_tag('summary');summary.string='来源、原文核验与版本说明';details.append(summary)
  dedup=list(dict.fromkeys(notes))
  for text in dedup:details.append(BeautifulSoup(text,'html.parser'))
  p=soup.new_tag('p');p.string='本页的个人标记只改变显示，不改写认信原文。经文随读使用和合本2010，按需读取信望爱服务；旧版笔记请先导出再导入新域名。';details.append(p)
  a=soup.new_tag('a',href=REPO+'/releases');a.string='版本与恢复包 ↗';details.append(a);main.append(details)
  # Three-level TOC: groups -> lessons -> within-lesson sections.
  toc=soup.select_one('#toc');old=toc.select_one('.course-nav') if toc else None
  if old:
   replacement=soup.new_tag('nav',attrs={'class':'course-nav hierarchical-toc','aria-label':'分层课程目录'})
   current=main.select_one('.lesson[data-day]');current_n=int(current['data-day'])if current else None
   for name,start,end in [('总纲与罪苦',1,4),('救恩与信经',5,24),('圣道、圣礼与教会',25,31),('感恩与十诫',32,44),('祷告',45,52)]:
    group=soup.new_tag('details',attrs={'class':'toc-group'});group['open']=''if current_n and start<=current_n<=end or current_n is None and start==1 else None
    if group.get('open')is None:group.attrs.pop('open',None)
    sm=soup.new_tag('summary');sm.string=f'{name} · {start}–{end}';group.append(sm)
    for n in range(start,end+1):
     ld=soup.new_tag('details',attrs={'class':'toc-lesson'})
     if n==current_n:ld['open']=''
     sm=soup.new_tag('summary');a=soup.new_tag('a',href=f'day-{n:02}.html',attrs={'data-nav-day':str(n),'class':'day-link'});a.string=f'{n:02} {lessons[n-1]["title"]}';sm.append(a);ld.append(sm)
     for label,target in [('记忆地图',f'memory-day-{n}'),('指定原文',f'source-heidelberg-{first_q[n]}'),('本课笔记',f'lesson-note-{n}')]:
      link=soup.new_tag('a',href=f'day-{n:02}.html#{target}',attrs={'class':'toc-sub-link'});link.string=label;ld.append(link)
     group.append(ld)
    replacement.append(group)
   old.replace_with(replacement)
   controls=BeautifulSoup('<div class="toc-level-controls"><button type="button" data-toc-depth="1">一级</button><button type="button" data-toc-depth="2">二级</button><button type="button" data-toc-depth="3">三级</button></div>','html.parser')
   replacement.insert_before(controls)
  # Page outline adds headings without duplicating or flattening original text.
  outline=soup.new_tag('details',attrs={'class':'toc-outline','open':''});sm=soup.new_tag('summary');sm.string='本页模块';outline.append(sm)
  for i,h in enumerate(main.select('h1,h2'),1):
   if h.find_parent(class_='memory-map-v5') or h.find_parent(id='page-notes'):continue
   if not h.get('id'):h['id']=f'outline-{i}'
   a=soup.new_tag('a',href='#'+h['id']);a.string=h.get_text(' ',strip=True);outline.append(a)
  if toc:toc.select_one('.global-nav').insert_after(outline)
  # Quiet right-hand navigation rail, one icon per row.
  rail='<nav class="navigation-rail" aria-label="快捷导航">'+''.join(f'<button type="button" data-nav-action="{action}" aria-label="{label}" title="{label}">{icon(glyph)}</button>'for action,label,glyph in [('back','返回','arrow'),('forward','前进','arrow'),('top','到顶部','arrow'),('bottom','到底部','arrow')])+f'<a href="index.html" aria-label="回到主页" title="回到主页">{icon("book")}</a></nav>'
  soup.body.append(BeautifulSoup(rail,'html.parser'))
  soup.head.append(soup.new_tag('link',rel='stylesheet',href='reader-v5.css'))
  script=soup.new_tag('script',src='reader-v5.js');script['defer']='';soup.head.append(script)
  html=str(soup).replace('2026.11.30 · v4.0.0','2026.12.01 · v5.0.0').replace('2026.11.30 · V4','2026.12.01 · V5')
  html=html.replace('https://github.com/07-Je-GT-Love-Personal-20260918/heidelberg-52-GTstudy',REPO)
  path.write_text(html,encoding='utf8')
  snapshots[path.name]={'memory_maps':len(soup.select('.memory-map-v5')),'provenance_blocks':len(dedup)}
 for name in ['reader-v5.css','reader-v5.js']:shutil.copyfile(root/name,out/name)
 (root/'qa/v5-build-report.json').write_text(json.dumps({'pages':snapshots,'maps_total':sum(r['memory_maps']for r in snapshots.values())},ensure_ascii=False,indent=2),encoding='utf8')
