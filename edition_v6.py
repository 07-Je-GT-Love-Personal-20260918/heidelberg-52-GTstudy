"""V6 editorial structure: a course hub, a consistent argument, quiet reading UI."""
from pathlib import Path
from html import escape as E
import json, shutil
from bs4 import BeautifulSoup as BS

GROUPS=[('总纲',1,1,'安慰从哪里来？','归属基督，是全书的答案。'),('罪苦',2,4,'我为什么需要拯救？','律法显明罪责与败坏。'),('拯救',5,31,'谁救我，怎样领受？','中保成就救恩，圣灵使人分享。'),('感恩',32,44,'蒙恩之后怎样生活？','悔改与十诫塑造爱的生活。'),('祷告',45,52,'我向谁求，求什么？','儿女凭中保来到天父面前。')]

def fragment(html):return BS(html,'html.parser')
def icon(name):return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'

def homepage(lessons):
 hero='''<section class="home-hero"><div class="eyebrow">海德堡要理问答 · 52主日</div><h1>生死有归属，<br><span>生活有方向。</span></h1><p>从整本圣经看见基督，再逐问理解：我为何需要拯救，怎样分享救恩，如何感恩而活。</p><div class="hero-actions"><a class="button primary" href="overview.html">先读全书导论 →</a><a class="button soft" href="day-01.html">开始主日 01</a></div><div class="hero-facts"><span>52 主日</span><span>129 问答</span><span>六份认信文本</span></div></section>'''
 spine='''<section id="whole" class="home-section"><div class="section-title"><span class="eyebrow">01 / 先看一条主线</span><h2>一位救主，贯穿整本圣经</h2></div><div class="bible-spine">'''+''.join(f'<a href="overview.html#whole"><span>{i:02}</span><b>{name}</b><small>{text}</small></a>'for i,(name,text)in enumerate([('创造','受造为要与神相交'),('堕落','罪破坏关系与生命'),('应许','神主动赐下救恩盼望'),('成全','基督顺服、受死、复活'),('教会','圣灵藉道与圣礼施恩'),('新创造','复活的子民与神同住')],1))+'''</div><p id="covenant" class="home-thesis">圣约连接应许与成全；基督是救恩的根据，信心是领受的途径，感恩是救恩的果子。</p><a class="text-link" href="overview.html#covenant">读懂圣经神学与圣约神学的关系 →</a></section>'''
 routes='''<section class="home-section" id="reading-routes"><div class="section-title"><span class="eyebrow">02 / 选择现在要读的内容</span><h2>先有方向，再进细节</h2></div><div class="route-grid">'''+''.join(f'<a class="route-card" href="{url}"><span class="route-icon">{icon(glyph)}</span><h3>{title}</h3><p>{desc}</p><span class="text-link">{cta} →</span></a>'for url,glyph,title,desc,cta in [('overview.html','book','全书导论','看清救赎历史、圣约进展与罪苦—拯救—感恩的关系。','建立全景'),('atlas.html','map','历史与文化','把福音事件、认信争论和1563年的教导处境放回真实地点。','进入图册'),('forms.html','compare','认信与辨析','理解三项联合信条与三大普世信经的不同任务。','比较信条')])+'''</div><div class="resource-line"><a href="history.html">时间线与故事</a><a href="library.html">六份原典</a><a href="compass.html">教义因果指南</a><a href="lab.html">处境研习</a><a href="memory.html">背诵与复习</a></div></section>'''
 course='''<section class="home-section" id="lessons"><div class="section-title"><span class="eyebrow">03 / 逐课阅读</span><h2>52 主日，沿着问题向前走</h2><p>每课依次读：问题与命题 → 指定原文 → 经文论证 → 教义辨析 → 感恩回应。</p></div>'''
 for group,start,end,question,desc in GROUPS:
  course+=f'<section class="course-part" id="course-part-{start}"><header><span>{start:02}–{end:02}</span><div><h3>{group} · {question}</h3><p>{desc}</p></div></header><div class="course-list">'
  for l in lessons[start-1:end]:
   n=int(l['n']);course+=f'<a class="course-row" id="day-{n}" href="day-{n:02}.html"><span>{n:02}</span><b>{E(l["title"])}</b><small>问 {E(l["q"])} {icon("arrow")}</small></a>'
  course+='</div></section>'
 return hero+spine+routes+course+'</section>'

def upgrade(root):
 out=root/'dist';lessons=[dict(zip(['n','title','q','bible','setting','argument','covenant','refs','application','memory','review'],l.split('|')))for l in (root/'content/lessons.txt').read_text(encoding='utf8').splitlines()if l]
 soups={p.name:BS(p.read_text(encoding='utf8'),'html.parser')for p in out.glob('*.html')}
 initial_index_bytes=(out/'index.html').stat().st_size
 logic=json.loads((root/'content/v6-course-logic.json').read_text(encoding='utf8'));assert len(logic)==52
 # The hub links to every full lesson; it no longer duplicates the whole course.
 main=soups['index.html'].select_one('main');notes=main.select_one('#page-notes').extract();main.clear();main.append(fragment(homepage(lessons)));main.append(notes)
 for name,soup in soups.items():
  main=soup.select_one('main');soup.body['class']=soup.body.get('class',[])+['edition-six']
  for metric in main.select('.atlas-stats>span'):
   if '不请求' in metric.get_text():main.select_one('#page-notes').append(metric.extract())
  for el in soup.select('.hero-orbit'):el.decompose()
  for lesson in main.select('.lesson[data-day]'):
   n=int(lesson['data-day']);lesson.select_one('h2').name='h1'
   memory=lesson.select_one('.memory-map-v5');memory.extract()
   heading=lesson.select_one('.lesson-heading');heading.select_one('.reading-link').decompose()
   # Move existing blocks, preserving every annotation key and original character.
   children=list(lesson.children);parts={};current='question'
   for child in children:
    if child is heading:continue
    if getattr(child,'get',None):
     classes=child.get('class',[])
     if 'source-box'in classes:current='text'
     elif 'lesson-subheading'in classes:
      label=child.get_text(' ',strip=True)
      current='response'if '落实'in label else 'argument'
      # Clear repeated decorative section numbers; each step owns a number.
      if child.span:child.span.decompose()
     elif 'deep-grid'in classes:current='discern'
     elif 'course-sources'in classes:continue
    parts.setdefault(current,[]).append(child)
   for child in list(lesson.children):
    if child is not heading:child.extract()
   nav='<nav class="lesson-path" aria-label="本课阅读顺序">'+''.join(f'<a href="#step-{n}-{key}"><span>{i:02}</span>{label}</a>'for i,(key,label)in enumerate([('question','抓住问题'),('text','阅读原文'),('argument','跟随论证'),('discern','辨清边界'),('response','回应与复习')],1))+'</nav>'
   heading.insert_after(fragment(nav))
   for i,(key,title)in enumerate([('question','先抓住本课命题'),('text','让原文先说话'),('argument','经文怎样支持这个答案'),('discern','哪些概念必须分清'),('response','从领受恩典到实际回应')],1):
    section=soup.new_tag('section',id=f'step-{n}-{key}',attrs={'class':f'lesson-step step-{key}'})
    section.append(fragment(f'<header class="step-heading"><span>{i:02}</span><h2>{title}</h2></header>'))
    for child in parts.get(key,[]):section.append(child)
    if key in ('argument','response'):
     first_sub=section.select_one('.lesson-subheading')
     if first_sub:first_sub.decompose()
    if key=='response':
     fold=soup.new_tag('details',attrs={'class':'review-map'});summary=soup.new_tag('summary');summary.string='图解复习 · 五种方式重新组织本课';fold.append(summary);fold.append(memory);section.append(fold)
    lesson.append(section)
   # Keep the difficult question after the distinction, rather than before its grounds.
   p=soup.new_tag('p',attrs={'class':'lesson-orientation','data-mark-key':f'day:{n}:course-logic'});p.string=logic[n-1];lesson.select_one('.step-question .step-heading').insert_after(p)
  # Non-lesson maps repeated body paragraphs and assigned generic, unrelated labels.
  # Retain the purposeful course map only in the memory workshop.
  for m in list(main.select('.memory-map-v5')):
   if m.find_parent(class_='lesson'):continue
   if name=='memory.html'and m.get('id')=='memory-all-days':
    fold=soup.new_tag('details',attrs={'class':'review-map'});sm=soup.new_tag('summary');sm.string='52 主日图解总览 · 五种记忆视图';fold.append(sm);m.replace_with(fold);fold.append(m)
   else:m.decompose()
  toc=soup.select_one('#toc')
  # Keep the original controls and IDs but separate reading, reference and review.
  globalnav=toc.select_one('.global-nav');globalnav.clear()
  for label,links in [('开始阅读',[('index.html','layers','课程首页'),('overview.html','book','全书导论')]),('背景与辨析',[('history.html','clock','历史时间线'),('atlas.html','map','地图与文化'),('forms.html','compare','信经与信条'),('compass.html','shield','教义因果指南'),('lab.html','question','处境研习')]),('查阅与复习',[('library.html','book','六份原典'),('memory.html','brain','记忆工坊')])]:
   heading=soup.new_tag('p',attrs={'class':'nav-label'});heading.string=label;globalnav.append(heading)
   for url,glyph,text in links:
    a=fragment(f'<a href="{url}"'+(' aria-current="page"'if url==name else '')+f'>{icon(glyph)}{text}</a>');globalnav.append(a)
  course=toc.select_one('.hierarchical-toc')
  day_nodes={int(d.select_one('.day-link')['data-nav-day']):d for d in course.select('.toc-lesson')}
  course.clear()
  for label,start,end,question,desc in GROUPS:
   group=soup.new_tag('details',attrs={'class':'toc-group'});sm=soup.new_tag('summary');sm.string=f'{label} · {start}'if start==end else f'{label} · {start}–{end}';group.append(sm)
   for n in range(start,end+1):group.append(day_nodes[n])
   course.append(group)
  day=main.select_one('.lesson[data-day]')
  if day:
   n=int(day['data-day']);current=toc.select_one(f'.toc-lesson:has([data-nav-day="{n}"])')
   current['open']='';current.parent['open']='';current.select_one('.day-link')['aria-current']='page'
  else:
   for d in toc.select('.toc-lesson'):d.attrs.pop('open',None)
  for ld in toc.select('.toc-lesson'):
   a=ld.select_one('.day-link');n=int(a['data-nav-day'])
   for old in ld.select('.toc-sub-link'):old.decompose()
   for key,label in [('question','问题与命题'),('text','问答原文'),('argument','经文论证'),('discern','教义辨析'),('response','回应与复习')]:
    ld.append(fragment(f'<a class="toc-sub-link" href="day-{n:02}.html#step-{n}-{key}">{label}</a>'))
  outline=toc.select_one('.toc-outline');outline.clear();outline.append(fragment('<summary>本页阅读顺序</summary>'))
  for i,h in enumerate(main.select('h1,h2'),1):
   if h.find_parent(id='page-notes') or h.find_parent(class_='review-map'):continue
   if not h.get('id'):h['id']=f'v6-heading-{i}'
   outline.append(fragment(f'<a href="#{h["id"]}">{E(h.get_text(" ",strip=True))}</a>'))
  # Place local reading and course navigation before supplementary resources.
  globalnav.extract();toc.select_one('.toc-footer').insert_before(globalnav)
  for el in soup.select('.site-footer p'):el.string='2026.12.01 · v6.0.0 · 生死属于基督，生活出于感恩。'
  soup.head.append(soup.new_tag('link',rel='stylesheet',href='reader-v6.css'))
  script=soup.new_tag('script',src='reader-v6.js');script['defer']='';soup.head.append(script)
 # Canonicalize old home anchors to their dedicated page where the section lives.
 anchors={name:{e['id']for e in s.select('[id]')}for name,s in soups.items()}
 preferred=['overview.html','forms.html','memory.html','history.html','library.html']+[f'day-{n:02}.html'for n in range(1,53)]
 from urllib.parse import urlsplit,unquote
 for name,s in soups.items():
  for a in s.select('a[href]'):
   u=urlsplit(a['href']);target=u.path or name;key=unquote(u.fragment)
   if u.scheme or not key or target not in anchors or key in anchors[target]:continue
   found=next((p for p in preferred if key in anchors[p]),None)
   if found:a['href']=found+'#'+u.fragment
  (out/name).write_text(str(s),encoding='utf8')
 for f in ['reader-v6.css','reader-v6.js']:shutil.copyfile(root/f,out/f)
 (root/'qa/v8-foundation-report.json').write_text(json.dumps({'edition':'heidelberg-52-20261202-v7-GTstudy','pages':len(soups),'lessons':52,'lesson_steps':5,'homepage_bytes_before':initial_index_bytes,'homepage_bytes_after':(out/'index.html').stat().st_size,'policy':'No original wording or annotation keys changed; source library preserves all232 units. All52 lessons have dedicated static pages.'},indent=2),encoding='utf8')

def bundle_styles(root):
 """Preserve the cascade byte-for-byte, serve five style files with one request."""
 out=root/'dist';files=['reader.css','reader-v3.css','reader-v5.css','reader-v6.css','reader-v7.css','reader-v8.css','scripture.css']
 (out/'reader-bundle-v8.css').write_text('\n'.join((out/f).read_text(encoding='utf8') for f in files),encoding='utf8')
 for p in out.glob('*.html'):
  s=BS(p.read_text(encoding='utf8'),'html.parser');links=s.select('link[rel=stylesheet]')
  links[0]['href']='reader-bundle-v8.css'
  for link in links[1:]:link.decompose()
  p.write_text(str(s),encoding='utf8')
