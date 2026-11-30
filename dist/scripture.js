(()=>{
const box=document.createElement('section');
box.id='scripture-reader';box.className='scripture-reader';box.hidden=true;
box.setAttribute('role','region');box.setAttribute('aria-label','经文随读');
box.innerHTML='<header><div><small>和合本修订版 · 2010</small><h2 id="scripture-title"></h2></div><button type="button" aria-label="关闭经文">×</button></header><p>经文由信望爱原站提供；可在其中阅读相应章节。©2010 香港圣经公会。</p><div id="scripture-frame"></div><footer><a id="scripture-original" target="_blank" rel="noopener">原站阅读 ↗</a><span>再次点击同一引用关闭 · Esc 关闭</span></footer>';
document.body.append(box);let active=null;
function close(){box.hidden=true;box.querySelector('#scripture-frame').replaceChildren();if(active)active.setAttribute('aria-expanded','false');active=null}
box.querySelector('button').onclick=close;
document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
document.addEventListener('click',e=>{
 const a=e.target.closest('a[data-scripture]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;
 e.preventDefault();e.stopPropagation();if(active===a){close();return}
 close();active=a;a.setAttribute('aria-expanded','true');a.setAttribute('aria-controls','scripture-reader');
 box.querySelector('#scripture-title').textContent=a.dataset.scripture;
 box.querySelector('#scripture-original').href=a.href;
 const frame=document.createElement('iframe');frame.title=a.dataset.scripture+' · 和合本2010原站';frame.referrerPolicy='strict-origin-when-cross-origin';frame.src=a.href;
 box.querySelector('#scripture-frame').replaceChildren(frame);box.hidden=false;
 requestAnimationFrame(()=>{const r=a.getBoundingClientRect(),top=box.getBoundingClientRect().top;if(r.bottom>top-12){const header=document.querySelector('.topbar').getBoundingClientRect().height;window.scrollBy({top:r.top-header-20,behavior:'instant'})}});
});
})();
