"""Add scripture links without changing a single original text character."""
from html.parser import HTMLParser
from html import escape
from pathlib import Path
from urllib.parse import urlencode
import re,json

BOOKS=[
('创|创世记','創'),('出|出埃及记','出'),('利|利未记','利'),('民|民数记','民'),('申|申命记','申'),('书|约书亚记','書'),('士|士师记','士'),('得|路得记','得'),('撒上|撒母耳记上','撒上'),('撒下|撒母耳记下','撒下'),('王上|列王纪上','王上'),('王下|列王纪下','王下'),('代上|历代志上','代上'),('代下|历代志下','代下'),('拉|以斯拉记','拉'),('尼|尼希米记','尼'),('斯|以斯帖记','斯'),('伯|约伯记','伯'),('诗|诗篇','詩'),('箴|箴言','箴'),('传|传道书','傳'),('歌|雅歌','歌'),('赛|以赛亚书','賽'),('耶|耶利米书','耶'),('哀|耶利米哀歌','哀'),('结|以西结书','結'),('但|但以理书','但'),('何|何西阿书','何'),('珥|约珥书','珥'),('摩|阿摩司书','摩'),('俄|俄巴底亚书','俄'),('拿|约拿书','拿'),('弥|弥迦书','彌'),('鸿|那鸿书','鴻'),('哈|哈巴谷书','哈'),('番|西番雅书','番'),('该|哈该书','該'),('亚|撒迦利亚书','亞'),('玛|玛拉基书','瑪'),
('太|马太福音','太'),('可|马可福音','可'),('路|路加福音','路'),('约|约翰福音','約'),('徒|使徒行传','徒'),('罗|罗马书','羅'),('林前|哥林多前书','林前'),('林后|哥林多后书','林後'),('加|加拉太书','加'),('弗|以弗所书','弗'),('腓|腓立比书','腓'),('西|歌罗西书','西'),('帖前|帖撒罗尼迦前书','帖前'),('帖后|帖撒罗尼迦后书','帖後'),('提前|提摩太前书','提前'),('提后|提摩太后书','提後'),('多|提多书','多'),('门|腓利门书','門'),('来|希伯来书','來'),('雅|雅各书','雅'),('彼前|彼得前书','彼前'),('彼后|彼得后书','彼後'),('约壹|约翰一书','約一'),('约贰|约翰二书','約二'),('约叁|约翰三书','約三'),('犹|犹大书','猶'),('启|启示录','啟')]
aliases={a:b for names,b in BOOKS for a in names.split('|')}
pattern=re.compile('(?:('+'|'.join(sorted(aliases,key=len,reverse=True))+r')\s*|(?<=[；;])\s*)(\d{1,3})(?:(?:[:：])(\d{1,3})(?:\s*[-–—]\s*\d{1,3}(?::\d{1,3})?)?(?:[,，]\s*\d{1,3}(?:[-–—]\d{1,3})?)*|章)?')
class Linker(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=False);self.out=[];self.stack=[];self.count=0
 def handle_starttag(self,tag,attrs):
  self.out.append(self.get_starttag_text());self.stack.append(tag) if tag not in ('meta','link','img','br','hr','input','source','use','path') else None
 def handle_startendtag(self,tag,attrs):self.out.append(self.get_starttag_text())
 def handle_endtag(self,tag):
  self.out.append('</'+tag+'>')
  if tag in self.stack:self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
 def handle_data(self,text):
  if 'main' not in self.stack or any(t in self.stack for t in ('a','script','style','button','textarea','svg')):self.out.append(text);return
  last=[None]
  def sub(m):
   if m[1]:last[0]=aliases[m[1]]
   if not last[0] or int(m[2])>150:return m[0]
   self.count+=1
   params={'chineses':last[0],'chap':m[2],'VERSION':'rcuv','TABFLAG':0}
   if m[3]:
    verses=re.split('[:：]',m[0],maxsplit=1)[1].replace('–','-').replace('—','-').replace('，',',').replace(' ','')
    cross=re.fullmatch(r'(\d+)-(\d+):(\d+)',verses)
    if cross:params.update(sec=cross[1],chap2=cross[2],sec2=cross[3])
    else:params['sec']=verses
   url='https://bible.fhl.net/gbdoc/new/read.php?'+urlencode(params)
   return '<a class="verse-link" href="'+escape(url,quote=True)+'" data-scripture="'+escape(m[0],quote=True)+'" target="_blank" rel="noopener">'+m[0]+'</a>'
  self.out.append(pattern.sub(sub,text))
 def handle_entityref(self,name):self.out.append('&'+name+';')
 def handle_charref(self,name):self.out.append('&#'+name+';')
 def handle_decl(self,decl):self.out.append('<!'+decl+'>')
 def handle_comment(self,data):self.out.append('<!--'+data+'-->')
def upgrade_scripture(root):
 rows=[]
 for p in (root/'dist').glob('*.html'):
  parser=Linker();parser.feed(p.read_text(encoding='utf8'));html=''.join(parser.out).replace('</head>','<link rel="stylesheet" href="scripture.css"><script src="scripture.js" defer></script></head>')
  p.write_text(html,encoding='utf8');rows.append({'page':p.name,'linked':parser.count})
 for name in ['scripture.css','scripture.js']:(root/'dist'/name).write_bytes((root/name).read_bytes())
 (root/'qa/v7-scripture-coverage.json').write_text(json.dumps({'method':'Text-node transformation in main, preserving words; explicit Chinese book names with chapter/verse. Existing links and code excluded.','pages':rows,'total':sum(x['linked']for x in rows)},ensure_ascii=False,indent=2),encoding='utf8')
