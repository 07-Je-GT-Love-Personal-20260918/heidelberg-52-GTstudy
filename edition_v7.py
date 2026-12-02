"""Original scripture-to-catechism atlas, informed by a read-only reference study."""
from pathlib import Path
from html import escape as E
from bs4 import BeautifulSoup as BS
import json,shutil
from edition_v6 import icon,fragment

PRIMARY=['prayer','image','image','image','sacrifice','incarnation','promise','incarnation','incarnation','prayer','exodus','king','incarnation','incarnation','crosslife','crosslife','crosslife','king','king','newheart','gather','crosslife','promise','thanks','gather','signs','signs','signs','signs','signs','gather','thanks','newheart','exodus','thanks','thanks','thanks','gather','thanks','thanks','thanks','thanks','thanks','thanks','prayer','prayer','prayer','king','prayer','prayer','prayer','prayer']
ROUTES=[('唯一的安慰',[1,10,19,22],'从归属基督，读到护理、审判与复活的盼望。'),('信心与确据',[7,20,23,25],'分清信心的对象、源头、益处与坚固的途径。'),('赎罪与相通',[15,16,28,29,30],'先看一次成全，再看圣餐怎样印证同一恩惠。'),('恩典与顺服',[23,24,32,33,34],'从称义根据读到更新果子，避免功劳与放纵两端。'),('圣约与教会',[6,21,27,31],'从应许与成全，读到群体、记号与合宜劝戒。'),('祷告与争战',[45,46,50,51,52],'从儿女身份进入日常需要、赦免与保守。')]

def bridge_html(cases,lessons):
 menu=''.join(f'<button type="button" data-bridge="{c["id"]}" aria-controls="bridge-focus" aria-pressed="{str(i==0).lower()}"><span>{i+1:02}</span>{icon(c["icon"])}<b>{E(c["title"])}</b><small>{E(c["era"])}</small></button>'for i,c in enumerate(cases))
 panels=''.join(f'<article class="bridge-focus-panel" data-bridge-panel="{c["id"]}"'+(' hidden'if i else '')+f'><div><span class="eyebrow">{E(c["era"])}</span><h3>{E(c["title"])}</h3><p>{E(c["memory"])}</p></div><div><p class="bridge-ref">{E(c["refs"])}</p><a class="text-link" href="#bridge-{c["id"]}">读故事、论证与限度 →</a></div></article>'for i,c in enumerate(cases))
 daygrid=''.join(f'<a href="day-{n:02}.html" data-bridge-days="'+ ' '.join(c['id']for c in cases if n in c['days'])+f'" title="主日{n} · {E(l["title"])}" aria-label="主日{n} {E(l["title"])}">{n:02}</a>'for n,l in enumerate(lessons,1))
 html=f'''<section class="bridge-hero"><div class="eyebrow">GTstudy · 圣经与要理学习地图</div><h1>把要理，<span>读回圣经里。</span></h1><p>十二条原创桥梁，把历史中的应许与成全，连到今日的信心、教会、生活和祷告。</p><div class="bridge-hero-line"><span>{icon('book')} 先读经文处境</span><span>{icon('compare')} 再辨教义关系</span><span>{icon('brain')} 最后闭卷复述</span></div></section>
 <section class="reading-section" id="bridge-lab"><div class="section-title"><div class="eyebrow">01 / 一图找到关系</div><h2>选一条经文桥梁，找到相关主日</h2><p class="section-lead">每条联系都有理由：明确引用、正典互证、预表或主题关联，不能混作一种。</p></div><div class="bridge-menu" role="group" aria-label="选择经文桥梁">{menu}</div><div class="bridge-player"><button type="button" data-bridge-play>{icon('arrow')}逐步演示</button><span id="bridge-status" role="status">点选主题，蓝色主日即为相关课程。</span></div><div id="bridge-focus">{panels}</div><div class="bridge-day-grid" aria-label="52主日关联地图">{daygrid}</div><p class="bridge-hint">十二条桥梁按救赎历史与教导逻辑排列；同一主题可能跨越多个时代。点主日数字进入完整课程。</p></section>
 <section class="reading-section" id="bridge-paper"><div class="section-title"><div class="eyebrow">02 / 一页抓住核心</div><h2>只背一条中心、一段顺序、一个界限</h2></div><div class="table-scroll"><table><thead><tr><th>桥梁</th><th>一句记住</th><th>尚待回答的问题</th><th>进入主日</th></tr></thead><tbody>'''
 for c in cases:
  html+=f'<tr><th><a href="#bridge-{c["id"]}">{E(c["title"])}</a></th><td>{E(c["memory"])}</td><td>{E(c["question"])}</td><td>'+ ' · '.join(f'<a href="day-{n:02}.html">{n}</a>'for n in c['days'])+'</td></tr>'
 html+='</tbody></table></div></section><section class="reading-section" id="bridge-routes"><div class="section-title"><div class="eyebrow">03 / 以问题带动阅读</div><h2>六条主题路线，回到完整论证</h2></div><div class="bridge-routes">'
 for title,days,desc in ROUTES:
  html+=f'<article><h3>{E(title)}</h3><p>{E(desc)}</p><div>'+''.join(f'<a href="day-{n:02}.html">{n:02}</a>'+('<span>→</span>'if i<len(days)-1 else '')for i,n in enumerate(days))+'</div></article>'
 html+='</div></section>'
 for i,c in enumerate(cases,1):
  html+=f'''<section class="reading-section bridge-case" id="bridge-{c['id']}"><header class="bridge-case-heading"><span>{i:02}</span><div><div class="eyebrow">{E(c['era'])}</div><h2>{icon(c['icon'])}{E(c['title'])}</h2></div></header><div class="bridge-coordinates"><div><b>{icon('clock')}时间</b><p>{E(c['time'])}</p></div><div><b>{icon('map')}地点</b><p>{E(c['place'])}</p><a href="{c['map']}">相关区域图 →</a></div><div><b>{icon('layers')}文化处境</b><p>{E(c['culture'])}</p></div></div><p class="bridge-ref">{E(c['refs'])}</p><div class="bridge-reading"><article><h3>故事里发生了什么？</h3><p data-mark-key="bridge:{c['id']}:story">{E(c['story'])}</p><h3>怎样进入圣经与圣约主线？</h3><p data-mark-key="bridge:{c['id']}:theology">{E(c['theology'])}</p></article><article><h3>为什么能推出这个结论？</h3><ol class="bridge-chain">'''+''.join(f'<li data-mark-key="bridge:{c["id"]}:chain:{j}">{E(t)}</li>'for j,t in enumerate(c['chain'],1))+f'''</ol><div class="bridge-evidence"><b>联系的根据</b><p>{E(c['evidence'])}</p></div></article></div><div class="bridge-boundary"><b>{icon('shield')}必须守住的界限</b><p data-mark-key="bridge:{c['id']}:boundary">{E(c['boundary'])}</p></div><div class="bridge-confession"><b>认信定位 · 条目索引</b><span>{E(c['confession'])}</span><a href="library.html">核对六份指定原文 →</a></div><div class="bridge-related"><b>回到完整主日</b>'''+''.join(f'<a href="day-{n:02}.html">{n:02} {E(lessons[n-1]["title"])}</a>'for n in c['days'])+f'''</div><div class="bridge-recall"><span>一句记住</span><strong data-mark-key="bridge:{c['id']}:memory">{E(c['memory'])}</strong><details><summary>闭卷解释：{E(c['review'])}</summary><p>{E(c['answer'])}</p></details><p class="bridge-next">故事继续追问：{E(c['question'])}</p></div></section>'''
 return html

def upgrade(root):
 out=root/'dist';cases=json.loads((root/'content/v7-bridges.json').read_text(encoding='utf8'));assert len(cases)==12 and len(PRIMARY)==52
 byid={c['id']:c for c in cases}
 lessons=[dict(zip(['n','title','q','bible','setting','argument','covenant','refs','application','memory','review'],l.split('|')))for l in (root/'content/lessons.txt').read_text(encoding='utf8').splitlines()if l]
 for n,key in enumerate(PRIMARY,1):
  if n not in byid[key]['days']:byid[key]['days'].append(n);byid[key]['days'].sort()
 assert set(range(1,53))=={n for c in cases for n in c['days']}
 template=BS((out/'overview.html').read_text(encoding='utf8'),'html.parser');main=template.select_one('main');notes=main.select_one('#page-notes').extract();main.clear();main.append(fragment(bridge_html(cases,lessons)));main.append(notes)
 notes.insert(1,fragment('<p>本页为GTstudy原创解释与教学图。正式认信引文仍以原典库CCI指定中文文本为准。本页索引属于解释性联系，不替代经文上下文；年代与地点的不确定性在各桥梁内说明。</p>'))
 for c in cases:
  notes.append(fragment('<p>'+E(c['title'])+'：'+' · '.join(f'<a href="{u}" target="_blank" rel="noopener">CCI专题入口 {i+1}</a>'for i,u in enumerate(c['sources']))+'</p>'))
 notes.append(fragment('<p>组织与交互参考：<a href="https://07-je-cc-love-personal-20260918.github.io/bible-reformed-overview-CCstudy/index.html">CCstudy</a> · <a href="https://07-je-grok-love-personal-20260928.github.io/whole-bible-study-continental-GROKstudy/index.html">GROKstudy</a>。借鉴固定问题、关联导航和回忆层级；未搬用其正文、信条译文或源代码。可发现页面索引与实际重点研读范围记录在仓库qa目录，不声称穷尽CCI全站或所有外链。</p>'))
 template.title.string='圣经与要理学习地图 · 海德堡52 · GTstudy';template.body['data-page']='bridge';(out/'bridge.html').write_text(str(template),encoding='utf8')
 for path in out.glob('*.html'):
  s=BS(path.read_text(encoding='utf8'),'html.parser');main=s.select_one('main');nav=s.select_one('.global-nav');nav.insert(2,fragment(f'<a href="bridge.html">{icon("link")}圣经与要理学习地图</a>'))
  for a in nav.select('a[href]'):
   a.attrs.pop('aria-current',None)
   if a['href']==path.name:a['aria-current']='page'
  lesson=main.select_one('.lesson[data-day]')
  if lesson:
   n=int(lesson['data-day']);c=byid[PRIMARY[n-1]]
   panel=fragment(f'<details class="lesson-coordinate"><summary>{icon(c["icon"])}回到圣经处境 · {E(c["title"])}</summary><div><p><b>时间：</b>{E(c["time"])}</p><p><b>地点：</b>{E(c["place"])}</p><p>{E(c["culture"])}</p><p class="bridge-ref">{E(c["refs"])}</p><p class="bridge-mini-memory">{E(c["memory"])}</p><a href="bridge.html#bridge-{c["id"]}">看故事、因果与认信边界 →</a></div></details>')
   lesson.select_one('.lesson-context').insert_after(panel)
  if path.name=='index.html':
   cards=''.join(f'<a href="bridge.html#bridge-{c["id"]}" style="--bridge-hue:{[212,266,34,164][i%4]}"><span>{i+1:02}</span>{icon(c["icon"])}<b>{E(c["title"])}</b><small>{E(c["era"])}</small></a>'for i,c in enumerate(cases))
   main.select_one('#whole').insert_after(fragment('<section class="home-section home-bridges" id="learning-map"><div class="section-title"><div class="eyebrow">学习地图 / 从历史中的福音到今天的安慰</div><h2>十二条经文桥梁，连接五十二个主日</h2><p>先问故事怎样发生，再看教义为何成立。每个入口都有时代、地点、文化、论证与回忆题。</p></div><div class="home-bridge-grid">'+cards+'</div><a class="text-link" href="bridge.html">打开关联地图、一页纸与六条阅读路线 →</a></section>'))
   hero=main.select_one('.home-hero');hero['class'].append('home-hero-seven');hero.select_one('.hero-facts').insert_before(fragment('<div class="comfort-arc"><span>罪苦 <small>看见需要</small></span><i>→</i><span>拯救 <small>领受基督</small></span><i>→</i><span>感恩 <small>回应恩典</small></span></div>'))
  # Exact marks are deliberate, never automatic keyword substitution.
  for memory in main.select('.bridge-recall>strong[data-mark-key]'):
   button=s.new_tag('button',type='button',attrs={'data-mark-whole':memory['data-mark-key']});button.string='标记这句';memory.insert_after(button)
  for p in s.select('.site-footer p'):p.string='2026.12.02 · v7.0.0 · 一位救主，一条福音主线，五十二个主日。'
  outline=s.select_one('.toc-outline');outline.clear();outline.append(fragment('<summary>本页阅读顺序</summary>'))
  for i,h in enumerate(main.select('h1,h2'),1):
   if h.find_parent(id='page-notes')or h.find_parent(class_='review-map'):continue
   if not h.get('id'):h['id']=f'v7-heading-{i}'
   outline.append(fragment(f'<a href="#{h["id"]}">{E(h.get_text(" ",strip=True))}</a>'))
  s.head.append(s.new_tag('link',rel='stylesheet',href='reader-v7.css'));script=s.new_tag('script',src='reader-v7.js');script['defer']='';s.head.append(script)
  path.write_text(str(s),encoding='utf8')
 for name in ['reader-v7.css','reader-v7.js']:shutil.copyfile(root/name,out/name)
 search=json.loads((out/'search-index.json').read_text(encoding='utf8'))
 for c in cases:search.append({'title':'经文桥梁 · '+c['title'],'url':'bridge.html#bridge-'+c['id'],'body':' '.join(str(c[k])for k in ['time','place','culture','refs','story','chain','theology','boundary','confession','memory','review','answer'])})
 for doc in json.loads((root/'content/fulltexts.json').read_text(encoding='utf8'))['documents']:
  if doc['key']=='heidelberg':continue
  for i,section in enumerate(doc['sections'],1):search.append({'title':doc['title']+' · '+section['title'],'url':f'library.html#source-{doc["key"]}-{i}','body':section['text']})
 (out/'search-index.json').write_text(json.dumps(search,ensure_ascii=False),encoding='utf8')
 (root/'qa/v7-build-report.json').write_text(json.dumps({'edition':'heidelberg-52-20261202-v7-GTstudy','bridge_count':len(cases),'lesson_coordinate_panels':52,'primary_scene_by_day':dict(enumerate(PRIMARY,1)),'coverage':sorted({n for c in cases for n in c['days']}),'bridge_original_characters':sum(len(json.dumps(c,ensure_ascii=False))for c in cases)},ensure_ascii=False,indent=2),encoding='utf8')
