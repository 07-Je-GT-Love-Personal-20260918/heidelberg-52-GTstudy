(()=>{'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
// Drawer is closed on entry. It never shrinks the document or replaces native scrolling.
document.body.classList.remove('toc-open');$('#toc-toggle').setAttribute('aria-expanded','false');
$('#toc-toggle').onclick=()=>{const open=document.body.classList.toggle('toc-open');$('#toc-toggle').setAttribute('aria-expanded',String(open));if(open)$('#nav-search')?.focus()};
document.addEventListener('click',e=>{if(e.target.closest('#toc a')||(!e.target.closest('#toc')&&!e.target.closest('#toc-toggle'))){document.body.classList.remove('toc-open');$('#toc-toggle').setAttribute('aria-expanded','false')}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){$('#toc-toggle').setAttribute('aria-expanded','false');document.body.classList.remove('toc-open')}});
all('[data-course-filter]').forEach(button=>button.addEventListener('click',()=>{const value=button.dataset.courseFilter;all('[data-course-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));let a=1,b=52;if(value!=='all')[a,b]=value.split('-').map(Number);all('[data-course-day]').forEach(card=>{const n=+card.dataset.courseDay;card.hidden=n<a||n>b})}));
const layout=$('[data-v8-layout]');layout?.addEventListener('click',()=>{const active=$('.lesson').classList.toggle('v8-parallel');layout.setAttribute('aria-pressed',String(active));layout.lastChild.textContent=active?'回到顺序阅读':'原文与释读并读'});
})();
