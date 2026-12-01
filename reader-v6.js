(()=>{'use strict';
// No scroll polling, framework hydration, or automatic motion.
const path=document.querySelector('.lesson-path');
if(path){const links=[...path.querySelectorAll('a')];const observer=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){links.forEach(a=>{if(a.hash==='#'+entry.target.id)a.setAttribute('aria-current','step');else a.removeAttribute('aria-current')})}},{rootMargin:'-15% 0px -60% 0px'});document.querySelectorAll('.lesson-step').forEach(s=>observer.observe(s))}
// A direct link into a closed review map must reveal every ancestor first.
function reveal(){let e;try{e=document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch{return}for(let p=e;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true}
addEventListener('hashchange',reveal);reveal();
})();
