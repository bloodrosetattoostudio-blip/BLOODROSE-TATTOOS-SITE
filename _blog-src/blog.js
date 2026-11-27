
/* Journal: shared behaviour for the blog index and article pages */
(function(){
  var $=function(s,r){return (r||document).querySelector(s);},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s));};
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* toast */
  var toast=$('#toast'),tt;
  function say(t){if(!toast)return;toast.textContent=t;toast.classList.add('show');clearTimeout(tt);tt=setTimeout(function(){toast.classList.remove('show');},2200);}

  /* copy link */
  $$('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
    var url=b.getAttribute('data-copy')||location.href;
    try{navigator.clipboard.writeText(url).then(function(){say('Link copied');},function(){say(url);});}catch(e){say(url);}
  });});

  /* reading progress + back to top */
  var prog=$('#prog'),art=$('#article'),top=$('#totop');
  function onScroll(){
    if(prog&&art){var r=art.getBoundingClientRect(),h=r.height-innerHeight*.6;var p=Math.max(0,Math.min(1,-r.top/(h>0?h:1)));prog.style.transform='scaleX('+p.toFixed(4)+')';}
    if(top)top.classList.toggle('show',scrollY>innerHeight*1.2);
  }
  addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',onScroll);onScroll();
  if(top)top.addEventListener('click',function(){scrollTo({top:0,behavior:reduce?'auto':'smooth'});});

  /* table of contents: highlight the section being read */
  var links=$$('.toc a[href^="#"]');
  if(links.length&&'IntersectionObserver' in window){
    var secs=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));}).filter(Boolean);
    var tocIO=new IntersectionObserver(function(){
      var cur=secs[0];secs.forEach(function(s){if(s.getBoundingClientRect().top<innerHeight*.35)cur=s;});
      links.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+cur.id);});
    },{rootMargin:'-20% 0px -60% 0px',threshold:[0,1]});
    secs.forEach(function(s){tocIO.observe(s);});
    addEventListener('scroll',function(){var cur=secs[0];secs.forEach(function(s){if(s.getBoundingClientRect().top<innerHeight*.35)cur=s;});links.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+cur.id);});},{passive:true});
  }
  $$('.toc-m a').forEach(function(a){a.addEventListener('click',function(){var d=a.closest('details');if(d)d.open=false;});});

  /* reveal on scroll */
  if(!reduce&&'IntersectionObserver' in window){
    document.documentElement.classList.add('js-motion');
    var revIO=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');revIO.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px',threshold:.05});
    $$('.bv').forEach(function(el,i){var sib=[].filter.call(el.parentNode.children,function(c){return c.classList.contains('bv');});var k=sib.indexOf(el);if(k>0)el.style.setProperty('--d',(k%3)*0.08+'s');revIO.observe(el);});
  }

  /* ---------- Index: search + topic filter ---------- */
  var grid=$('#posts');
  if(grid){
    var q=$('#q'),chips=$$('[data-cat]'),count=$('#count'),empty=$('#empty'),cat='all';
    var cards=$$('.p-card[data-title]',grid);
    cards.forEach(function(c){var h=$('h3',c),p=$('p',c);c._h=h.textContent;c._p=p.textContent;});
    function esc(s){return s.replace(/[&<>"']/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m];});}
    function hi(text,term){if(!term)return esc(text);var i=text.toLowerCase().indexOf(term);if(i<0)return esc(text);return esc(text.slice(0,i))+'<mark>'+esc(text.slice(i,i+term.length))+'</mark>'+esc(text.slice(i+term.length));}
    function run(){
      var term=(q.value||'').trim().toLowerCase(),n=0;
      cards.forEach(function(c){
        var okCat=cat==='all'||c.dataset.cat===cat;
        var hay=(c.dataset.title+' '+c.dataset.tags+' '+c._p).toLowerCase();
        var ok=okCat&&(!term||hay.indexOf(term)>-1);
        c.hidden=!ok;if(ok)n++;
        $('h3',c).innerHTML=hi(c._h,term);$('p',c).innerHTML=hi(c._p,term);
      });
      count.textContent=n+(n===1?' article':' articles');
      empty.hidden=n>0;
    }
    function setCat(v){cat=v;chips.forEach(function(c){if(c.classList.contains('chip'))c.setAttribute('aria-pressed',c.dataset.cat===v?'true':'false');});run();}
    chips.forEach(function(c){c.addEventListener('click',function(){setCat(c.dataset.cat);if(c.classList.contains('topic'))$('#all-posts').scrollIntoView({behavior:reduce?'auto':'smooth'});});});
    q.addEventListener('input',run);
    var clr=$('#clear');if(clr)clr.addEventListener('click',function(){q.value='';setCat('all');q.focus();});
    if(location.hash.indexOf('#topic-')===0)setCat(location.hash.slice(7));
    run();
  }

  /* Index: ask the artists */
  var ask=$('#askForm');
  if(ask){ask.addEventListener('submit',function(e){e.preventDefault();
    var t=($('#askQ').value||'').trim(),c=$('#askCity').value;
    if(!t){$('#askErr').hidden=false;$('#askQ').focus();return;}
    $('#askErr').hidden=true;
    var url=waLink(c,'Hi Bloodrose Tattoos, I have a tattoo question for your journal: '+t);
    var a=$('#askSend');a.href=url;a.hidden=false;a.focus();
  });}

  /* ---------- Article tools ---------- */
  /* price estimator */
  var est=$('#est');
  if(est){
    var r=$('#estIn'),val=$('#estVal'),inch=$('#estInch'),offer=$('#estOffer'),go=$('#estGo'),city=$('#estCity');
    var RATE=+est.dataset.rate||1000;
    function fmt(n){return '₹'+n.toLocaleString('en-IN');}
    function upd(){var n=+r.value;inch.textContent=n+(n===1?' inch':' inches');val.textContent=fmt(n*RATE);offer.hidden=n<12;
      go.href=waLink(city.value,'Hi Bloodrose Tattoos, I read your tattoo price guide. I\'m planning a tattoo of about '+n+' inches. Can I get an exact quote at a free design consult?');}
    r.addEventListener('input',upd);city.addEventListener('change',upd);upd();
  }

  /* healing timeline */
  var tl=$('#tl');
  if(tl){
    var tabs=$$('[data-step]',tl),panes=$$('.tl-pane',tl),bar=$('#tlBar');
    function show(i){tabs.forEach(function(t,j){t.setAttribute('aria-pressed',j===i?'true':'false');});panes.forEach(function(p,j){p.hidden=j!==i;});bar.style.width=((i+1)/tabs.length*100)+'%';}
    tabs.forEach(function(t,i){t.addEventListener('click',function(){show(i);});});
    tl.addEventListener('keydown',function(e){var i=tabs.findIndex(function(t){return t.getAttribute('aria-pressed')==='true';});if(e.key==='ArrowRight'){show(Math.min(tabs.length-1,i+1));tabs[Math.min(tabs.length-1,i+1)].focus();}if(e.key==='ArrowLeft'){show(Math.max(0,i-1));tabs[Math.max(0,i-1)].focus();}});
    show(0);
  }

  /* ready-to-book checklist (remembered in this browser) */
  var ck=$('#ck');
  if(ck){
    var boxes=$$('input[type=checkbox]',ck),KEY='br-first-tattoo-checklist',score=$('#ckScore'),send=$('#ckSend');
    try{var saved=JSON.parse(localStorage.getItem(KEY)||'[]');boxes.forEach(function(b,i){b.checked=saved.indexOf(i)>-1;});}catch(e){}
    function upd2(){var done=boxes.filter(function(b){return b.checked;}).length;
      score.textContent=done+' of '+boxes.length+' ready';
      var left=boxes.filter(function(b){return !b.checked;}).map(function(b){return b.dataset.short;});
      send.href=waLink('Koregaon Park, Pune','Hi Bloodrose Tattoos, I\'m planning my first tattoo and would like a free design consult.'+(left.length?' I still need help with: '+left.join(', ')+'.':' I\'ve got my idea, placement and size ready.'));
      try{localStorage.setItem(KEY,JSON.stringify(boxes.map(function(b,i){return b.checked?i:-1;}).filter(function(i){return i>-1;})));}catch(e){}
    }
    boxes.forEach(function(b){b.addEventListener('change',upd2);});
    var rs=$('#ckReset');if(rs)rs.addEventListener('click',function(){boxes.forEach(function(b){b.checked=false;});upd2();});
    upd2();
  }
  /* studio safety scorecard */
  var sc=$('#sc');
  if(sc){
    var good=$$('input[data-flag=good]',sc),bad=$$('input[data-flag=bad]',sc),box=$('#scVerdict'),T=$('#scTitle'),X=$('#scText');
    function verdict(){
      var g=good.filter(function(b){return b.checked;}).length,r=bad.filter(function(b){return b.checked;}).length;
      box.className='verdict';
      if(r){box.classList.add('no');T.textContent='Walk away';X.textContent=r+(r===1?' red flag':' red flags')+'. A safe studio never cuts these corners. Keep looking.';}
      else if(g>=9){box.classList.add('ok');T.textContent='Looks safe to book';X.textContent=g+' of '+good.length+' checks seen and no red flags. Go ahead and plan your design.';}
      else if(g>0){box.classList.add('ask');T.textContent='Ask more questions';X.textContent=g+' of '+good.length+' checks seen. Ask the studio about the ones you didn\'t see before you book.';}
      else{T.textContent='Start ticking';X.textContent='Tick what you see on your visit to get a verdict.';}
    }
    good.concat(bad).forEach(function(b){b.addEventListener('change',verdict);});
    $('#scReset').addEventListener('click',function(){good.concat(bad).forEach(function(b){b.checked=false;});verdict();});
    $('#scCopy').addEventListener('click',function(){
      var t='Tattoo studio safety checklist (Bloodrose Tattoos)\n\nLook for:\n'+good.map(function(b){return '[ ] '+b.nextElementSibling.textContent;}).join('\n')+'\n\nWalk away if:\n'+bad.map(function(b){return '[ ] '+b.nextElementSibling.textContent;}).join('\n')+'\n\n'+location.href;
      try{navigator.clipboard.writeText(t).then(function(){say('Checklist copied');},function(){say('Copy not allowed here');});}catch(e){say('Copy not allowed here');}
    });
    verdict();
  }
})();
