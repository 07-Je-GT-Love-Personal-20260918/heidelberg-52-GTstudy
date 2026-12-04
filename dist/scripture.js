(()=>{
const box=document.createElement('section');
box.id='scripture-reader';box.className='scripture-reader';box.hidden=true;
box.setAttribute('role','region');box.setAttribute('aria-label','经文随读');
box.innerHTML='<header><div><small>和合本修订版 · 2010</small><h2 id="scripture-title"></h2></div><button type="button" aria-label="关闭经文">×</button></header><p>经文由信望爱原站提供；可在其中阅读相应章节。©2010 香港圣经公会。</p><div id="scripture-frame"></div><footer><a id="scripture-original" target="_blank" rel="noopener">原站阅读 ↗</a><span>再次点击同一引用关闭 · Esc 关闭</span></footer>';
document.body.append(box);let active=null,request=null;
function close(){request?.abort();request=null;box.hidden=true;box.querySelector('#scripture-frame').replaceChildren();if(active)active.setAttribute('aria-expanded','false');active=null}
async function read(a){
 const holder=box.querySelector('#scripture-frame'),controller=new AbortController();request=controller;
 holder.textContent='正在读取2010版经文…';
 const source=new URL(a.href),params=new URLSearchParams(source.search);
 params.delete('VERSION');params.delete('TABFLAG');params.set('version','rcuv');params.set('gb','1');
 const chars={'創':'创','書':'书','詩':'诗','傳':'传','賽':'赛','結':'结','彌':'弥','鴻':'鸿','該':'该','亞':'亚','瑪':'玛','約':'约','羅':'罗','後':'后','門':'门','來':'来','猶':'犹','啟':'启'};
 const book=[...params.get('chineses')].map(c=>chars[c]||c).join('');params.set('chineses',book);
 try{
  const response=await fetch('https://bible.fhl.net/json/qb.php?'+params,{signal:controller.signal,credentials:'omit'});
  if(!response.ok)throw Error('network');
  const data=await response.json();if(data.status!=='success'||data.version!=='rcuv'||!Array.isArray(data.record)||!data.record.length||data.record.some(r=>r.chineses!==book)||Number(data.record[0].chap)!==Number(params.get('chap')))throw Error('version or passage');
  if(params.has('chap2')&&Number(data.record.at(-1).chap)!==Number(params.get('chap2')))throw Error('incomplete range');
  if(controller.signal.aborted)return;
  const content=document.createDocumentFragment();
  for(const row of data.record){const p=document.createElement('p'),number=document.createElement('sup'),text=document.createElement('span');number.textContent=row.chap+':'+row.sec+' ';text.textContent=new DOMParser().parseFromString(row.bible_text,'text/html').body.textContent;p.append(number,text);content.append(p)}
  holder.replaceChildren(content);holder.classList.add('scripture-clean');
 }catch(error){if(controller.signal.aborted)return;holder.classList.remove('scripture-clean');holder.replaceChildren();const hint=document.createElement('p');hint.textContent='简洁视图暂不可用，正在使用原站阅读页。';const frame=document.createElement('iframe');frame.title=a.dataset.scripture+' · 和合本2010';frame.src=a.href;holder.append(hint,frame)}
}
box.querySelector('button').onclick=close;
document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
document.addEventListener('click',e=>{
 const a=e.target.closest('a[data-scripture]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;
 e.preventDefault();e.stopPropagation();if(active&&(active===a||active.href===a.href)&&!box.hidden){close();return}
 close();active=a;a.setAttribute('aria-expanded','true');a.setAttribute('aria-controls','scripture-reader');
 box.querySelector('#scripture-title').textContent=a.dataset.scripture;
 box.querySelector('#scripture-original').href=a.href;
 box.hidden=false;read(a);
 requestAnimationFrame(()=>{const r=a.getBoundingClientRect(),top=box.getBoundingClientRect().top;if(r.bottom>top-12){const header=document.querySelector('.topbar').getBoundingClientRect().height;window.scrollBy({top:r.top-header-20,behavior:'instant'})}});
});
})();
