// Starts a game page. Every file gets the version from version.txt, so nobody ever sees a mix of old and new files.
(()=>{const v=new URL(document.currentScript.src).search,m={"three":"../lobby/vendor/three.module.min.js","three/addons/":"../lobby/vendor/addons/"};
for(const f of['kit','textures','post','portraits'])m['../lobby/js/'+f+'.js']='../lobby/js/'+f+'.js'+v;
for(const f of['shell','sound','set','figures','fx','sculpt','unpack','people','gait','hero','progress','family','stone','things','tune','near'])m['../shared/'+f+'.js']='../shared/'+f+'.js'+v;
for(const f of['game','rules','house','pieces','table','count','feelings','sounds','stage','ui','camp','world','rooms','portals','look','guest','scare'])m['./'+f+'.js']='./'+f+'.js'+v;
const add=(t,o,p=document.head)=>{const e=Object.assign(document.createElement(t),o);p.append(e);return e};
add('link',{rel:'stylesheet',href:'../shared/game.css'+v});if(document.documentElement.dataset.css)add('link',{rel:'stylesheet',href:'style.css'+v});add('script',{type:'importmap',textContent:JSON.stringify({imports:m})});
const go=()=>{const t=document.getElementById('title').firstElementChild,l=document.createElement('div');l.id='loading';l.innerHTML='<div class="candle" aria-hidden="true"><i></i><b></b></div><div><p id="loadText" role="status">Finding a candle</p><div id="loadBar" role="progressbar" aria-label="Loading" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div></div>';t.querySelector('p').after(l);
import(new URL('game.js',document.baseURI).href).catch(e=>{console.error(e);l.innerHTML='<p>Loading failed. Please reload the page.</p>'})};go()})();
