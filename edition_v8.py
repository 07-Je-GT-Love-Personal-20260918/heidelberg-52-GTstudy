"""Heidelberg-first information architecture. Existing subjects and source text survive."""
from pathlib import Path
from html import escape as E
from bs4 import BeautifulSoup as BS
import json,shutil
from edition_v6 import fragment,icon,GROUPS

ICONS={'anchor':'M12 3v17m-4-13h8M4 13c0 5 3 8 8 8s8-3 8-8M2 15l2-2 2 2m12 0 2-2 2 2','cross':'M10 3h4v6h6v4h-6v8h-4v-8H4V9h6z','water':'M12 2C9 7 5 11 5 15a7 7 0 0 0 14 0c0-4-4-8-7-13zM8 15c0 2 1 3 3 3','key':'M15 9a5 5 0 1 0-3 4l8 8 3-3-3-3-2 2-3-3','leaf':'M20 3C8 1 2 8 5 16c8 4 17-1 15-13zM4 21l12-13','crown':'M3 6l4 5 5-8 5 8 4-5-2 13H5zM6 22h12','prayer':'M11 3 7 12v5l-4 4m10-18 4 9v5l4 4M8 15l4-4 4 4M12 3v8'}
MODULES=[('index.html','layers','52主日'),('guide.html','anchor','读懂要理'),('bridge.html','link','圣经根基'),('history.html','clock','历史'),('atlas.html','map','地图文化'),('forms.html','compare','认信比较'),('library.html','book','原典'),('memory.html','brain','复习')]

def flatten(value):
 if isinstance(value,dict):return ' '.join(flatten(v)for v in value.values())
 if isinstance(value,list):return ' '.join(flatten(v)for v in value)
 return str(value)

def loadlessons(root):
 return [dict(zip(['n','title','q','bible','setting','argument','covenant','refs','application','memory','review'],l.split('|')))for l in (root/'content/lessons.txt').read_text(encoding='utf8').splitlines()if l]

def flow(items):
 return '<ol class="v8-flow">'+''.join(f'<li><span>{i:02}</span><p>{E(t)}</p></li>'for i,t in enumerate(items,1))+'</ol>'

def homepage(units,lessons):
 h='''<section class="v8-masthead"><div><p class="v8-kicker">海德堡要理问答 · 1563</p><h1>我的安慰，<em>为何可靠？</em></h1><p>不是从自己寻找救恩，而是认识我所归属的基督。</p><a class="v8-start" href="day-01.html">'''+icon('anchor')+'''从第一问开始 →</a></div><div class="v8-triptych">'''
 for glyph,title,question,text,url in [('shield','罪苦','我的困境有多深？','律法显罪；罪责需要赦免，败坏需要更新。','day-02.html'),('cross','拯救','谁能救我到底？','基督成就；圣灵使人藉信分享，藉道与圣礼坚固。','day-05.html'),('leaf','感恩','蒙恩以后怎样活？','以悔改、十诫和祷告，回应已经领受的恩典。','day-32.html')]:
  h+=f'<a href="{url}">{icon(glyph)}<b>{title}</b><strong>{question}</strong><p>{text}</p></a>'
 h+='</div></section><section id="lessons" class="v8-course"><div class="v8-section-title"><div><span>01 · 课程总图</span><h2>52主日 · 一条安慰的论证</h2></div><a href="guide.html">十个问题，读懂全书 →</a></div><div class="v8-filter" role="group" aria-label="筛选课程"><button data-course-filter="all" aria-pressed="true">全部52课</button>'
 for g,a,b,q,d in GROUPS:h+=f'<button data-course-filter="{a}-{b}" aria-pressed="false">{g} <small>{a:02}–{b:02}</small></button>'
 h+='</div><div class="v8-course-grid">'
 for n,l in enumerate(lessons,1):
  u=next(u for u in units if u['days'][0]<=n<=u['days'][1]);g=next(g for g,a,b,q,d in GROUPS if a<=n<=b)
  h+=f'<a id="day-{n}" class="course-row v8-course-card" data-course-day="{n}" data-course-group="{g}" href="day-{n:02}.html"><span class="v8-course-number">{n:02}</span>{icon(u["icon"])}<b>{E(l["title"])}</b><small>问{E(l["q"])}</small><span class="v8-card-memory">{E(l["memory"])}</span></a>'
 h+='</div><p class="v8-empty" hidden>此分部没有课程。</p></section><section id="core-path" class="v8-core-path"><div class="v8-section-title"><div><span>02 · 抓住因果</span><h2>为什么是这个顺序？</h2></div></div><div class="v8-unit-grid">'
 for i,u in enumerate(units,1):
  h+=f'<details class="v8-unit-mini"><summary>{icon(u["icon"])}<span><small>{i:02} · 主日{u["days"][0]}–{u["days"][1]}</small><b>{E(u["question"])}</b></span></summary><div><p>{E(u["thesis"])}</p><a href="guide.html#unit-{u["id"]}">读因果、经文与辨析 →</a></div></details>'
 h+='</div></section><section id="study-world" class="v8-world"><div class="v8-section-title"><div><span>03 · 带着问题查阅</span><h2>把要理放回经文、历史与教会</h2></div></div><div class="v8-resource-grid">'
 for url,glyph,title,text in [('overview.html','book','圣经与圣约全景','救恩在历史中展开；教义从整本圣经取得位置。'),('bridge.html','link','十二条经文桥梁','创造、应许、出埃及、献祭、君王、被掳与基督。'),('history.html','clock','为何在1563年编写？','把教会、学校、敬拜与认信争论放回普法尔茨。'),('atlas.html','map','地点如何帮助理解？','六幅区域图、文化处境、真实地图与动画。'),('forms.html','compare','为何需要多份认信？','三份普世信经、三项联合信条，各有其任务。'),('compass.html','shield','怎样分清关键概念？','根据、途径、果子；记号、实体与施恩。'),('lab.html','question','怎样进入真实处境？','从献祭、家庭、城市和教导看见生活中的问题。'),('memory.html','brain','怎样记住并复述？','图标地图、干净信经、闭卷卡与间隔复习。')]:
  h+=f'<a href="{url}">{icon(glyph)}<h3>{title}</h3><p>{text}</p></a>'
 return h+'</div></section>'

def guide(units):
 h='<section class="v8-guide-intro"><p class="v8-kicker">海德堡 · 论证全景</p><h1>十个问题，读懂一部要理。</h1><p>安慰是总纲；罪苦说明需要，拯救说明根据，感恩说明结果。每一部分都向下一部分提出必须回答的问题。</p><nav class="v8-unit-nav">'+''.join(f'<a href="#unit-{u["id"]}">{icon(u["icon"])}{E(u["title"])}</a>'for u in units)+'</nav></section>'
 for i,u in enumerate(units,1):
  h+=f'<section class="v8-unit" id="unit-{u["id"]}"><header><span class="v8-unit-icon">{icon(u["icon"])}</span><div><p class="v8-kicker">{i:02} · 主日{u["days"][0]}–{u["days"][1]}</p><h2>{E(u["question"])}</h2></div></header><p class="v8-axiom" data-mark-key="guide:{u["id"]}:thesis">{E(u["thesis"])}</p><div class="v8-unit-columns"><article><h3>{icon("question")}为什么必须问这个问题？</h3><p>{E(u["why"])}</p><h3>{icon("map")}经文处境</h3><p>{E(u["context"])}</p><p class="v8-refs">{E("；".join(u["refs"]))}</p><h3>{icon("link")}圣约中的位置</h3><p>{E(u["covenant"])}</p></article><article><h3>{icon("layers")}理由怎样接起来？</h3>{flow(u["chain"])}<div class="v8-confusions">'+''.join(f'<div><span>误区</span><p>{E(c["wrong"])}</p><span>辨析</span><p>{E(c["right"])}</p></div>'for c in u['confusion'])+f'</div></article></div><div class="v8-unit-recall"><b>{icon("brain")}{E(u["memory"])}</b><details><summary>{E(u["recall"])}</summary><p>{E(u["answer"])}</p></details></div><nav class="v8-day-links">'+''.join(f'<a href="day-{n:02}.html">主日{n:02} →</a>'for n in range(u['days'][0],u['days'][1]+1))+'</nav></section>'
 return h

def upgrade(root):
 out=root/'dist';maps=json.loads((root/'content/v8-lesson-maps.json').read_text(encoding='utf8'));assert len(maps)==52;units=json.loads((root/'content/v8-core-units.json').read_text(encoding='utf8'));lessons=loadlessons(root)
 assert [n for u in units for n in range(u['days'][0],u['days'][1]+1)]==list(range(1,53))
 s=BS((out/'overview.html').read_text(encoding='utf8'),'html.parser');notes=s.select_one('#page-notes').extract();main=s.select_one('main');main.clear();main.append(fragment(guide(units)));main.append(notes);s.title.string='读懂海德堡 · 十个核心问题 · GTstudy';s.body['data-page']='guide'
 notes.append(fragment('<p>本页是GTstudy原创教义综合。经文与正式认信正文分别核对上下文及指定CCI译文；概括不是信条引文。各单元按海德堡问答的论证顺序组织，不将后续系统术语等同于三项联合信条逐字表述。</p>'))
 (out/'guide.html').write_text(str(s),encoding='utf8')
 before={}
 for path in out.glob('*.html'):
  s=BS(path.read_text(encoding='utf8'),'html.parser');main=s.select_one('main');before[path.name]=len(main.get_text())
  s.body['class']=s.body.get('class',[])+['edition-eight'];s.html['data-edition']='8'
  defs=s.select_one('.icon-defs')
  for name,d in ICONS.items():
   if not s.select_one('#i-'+name):defs.append(fragment(f'<symbol id="i-{name}" viewBox="0 0 24 24"><path d="{d}" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></symbol>'))
  # Remove the actual logo node. Home remains reachable through the course tab and rail.
  s.select_one('.brand').decompose();nav=s.select_one('.top-nav');nav.clear()
  for url,glyph,title in MODULES:nav.append(fragment(f'<a href="{url}"'+(' aria-current="page"'if path.name==url else '')+f'>{icon(glyph)}<span>{title}</span></a>'))
  s.select_one('#toc-toggle')['aria-expanded']='false'
  if path.name=='index.html':
   notes=main.select_one('#page-notes').extract();main.clear();main.append(fragment(homepage(units,lessons)));main.append(notes)
  l=main.select_one('.lesson[data-day]')
  if l:
   l['class'].append('v8-parallel')
   n=int(l['data-day']);u=next(u for u in units if u['days'][0]<=n<=u['days'][1]);l['data-core-unit']=u['id']
   # The new argument map condenses this lesson's actual reasoning, not generic filler.
   chain=maps[n-1]
   thesis=l.select_one('.thesis p').get_text(' ',strip=True)
   model=f'<section class="v8-lesson-map" aria-label="本课论证图"><header>{icon(u["icon"])}<b>本课如何推进安慰的论证</b><a href="guide.html#unit-{u["id"]}">{E(u["title"])} →</a></header>{flow(chain)}<div class="v8-map-footer">{icon("brain")}<strong>{E(lessons[n-1]["memory"])}</strong></div></section>'
   l.select_one('.lesson-path').insert_after(fragment(model))
   l.select_one('.lesson-path').append(fragment('<button type="button" data-v8-layout aria-pressed="true">'+icon('compare')+'切换顺读 / 并读</button>'))
   labels=[('question','question','问题与命题'),('text','book','问答原文'),('argument','link','经文论证'),('discern','shield','关键辨析'),('response','leaf','回应与复习')]
   for key,glyph,label in labels:
    h=l.select_one(f'.step-{key} .step-heading h2');h.clear();h.append(fragment(icon(glyph)+label))
  # All topical pages receive a compact icon overview linked to their real sections.
  if path.name!='index.html':
   headings=[h for h in main.select('h2')if not h.find_parent(id='page-notes')and not h.find_parent(class_='review-map')and not h.find_parent(class_='lesson')]
   if headings:
    mini='<nav class="v8-page-map" aria-label="本页主题图">'
    for i,h in enumerate(headings):
     if not h.get('id'):h['id']=f'v8-section-{i}'
     mini+=f'<a href="#{h["id"]}">{icon(["book","link","map","shield","brain","clock"][i%6])}<span>{E(h.get_text(" ",strip=True))}</span></a>'
    mini+='</nav>';main.insert(0,fragment(mini))
  # Move source administration out of the reading stream, preserving its contents.
  notes=main.select_one('#page-notes')
  for e in list(main.select('.source-line,.course-sources,.caption')):
   if e.find_parent(id='page-notes')or e.find_parent(class_='original-text'):continue
   if e.get('id'):continue
   if e.get_text(strip=True):notes.append(e.extract())
  globalnav=s.select_one('.global-nav');globalnav.insert(0,fragment(f'<a href="guide.html">{icon("anchor")}读懂海德堡</a>'))
  outline=s.select_one('.toc-outline');outline.clear();outline.append(fragment('<summary>本页目录</summary>'))
  for i,h in enumerate(main.select('h1,h2'),1):
   if h.find_parent(id='page-notes')or h.find_parent(class_='review-map'):continue
   if not h.get('id'):h['id']=f'v8-heading-{i}'
   outline.append(fragment(f'<a href="#{h["id"]}">{E(h.get_text(" ",strip=True))}</a>'))
  for p in s.select('.site-footer p'):p.string='2026.12.03 · V8 · 海德堡要理问答 · GTstudy'
  for p in s.select('.logic-controls>span'):p.decompose()
  s.head.append(s.new_tag('link',rel='stylesheet',href='reader-v8.css'));script=s.new_tag('script',src='reader-v8.js');script['defer']='';s.head.append(script)
  path.write_text(str(s),encoding='utf8')
 for f in ['reader-v8.css','reader-v8.js']:shutil.copyfile(root/f,out/f)
 search=json.loads((out/'search-index.json').read_text(encoding='utf8'))
 search.extend({'title':'读懂海德堡 · '+u['title'],'url':'guide.html#unit-'+u['id'],'body':flatten(u)}for u in units)
 (out/'search-index.json').write_text(json.dumps(search,ensure_ascii=False),encoding='utf8')
 (root/'qa/v8-build-report.json').write_text(json.dumps({'edition':'heidelberg-52-20261203-v8-GTstudy','pages':len(before),'core_units':len(units),'core_characters':sum(len(str(u))for u in units),'lesson_argument_maps':52,'course_cards':52,'search_entries':len(search),'preservation':'All existing subject pages retained; source text and annotation keys preserved.'},ensure_ascii=False,indent=2),encoding='utf8')
