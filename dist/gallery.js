const $=s=>document.querySelector(s),form=$('form'),[q,region,artist,year,sort]=form.elements,grid=$('main'),canvas=$('.canvas'),info=$('aside')
const keys=['geographic region:','artist:','year:'],featured=[6,15,20,7,14,8,19,4,12,18,9,5,17,3,16]
let all=[],shown=[],index=0,only=false,likes=new Set()
try{likes=new Set(JSON.parse(localStorage.carteles))}catch{}
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
const title=p=>(p.title||p['country:']||p[keys[0]]||p['Catalog Num:']).replace(/[\[\]]/g,'')
const nameOf=p=>(p['artist:']||'Artist unknown').split(', ').reverse().join(' ')
function el(tag,text,parent){const e=document.createElement(tag);e.textContent=text;parent.append(e);return e}
function heart(b,p){
 const on=likes.has(p.id)
 b.textContent=on?'♥':'♡';b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',(on?'Unsave ':'Save ')+p['Catalog Num:'])
 b.onclick=()=>{on?likes.delete(p.id):likes.add(p.id);try{localStorage.carteles=JSON.stringify([...likes])}catch{};heart(b,p);if(only)render()}
}
function render(){
 const terms=norm(q.value.trim()).split(/\s+/)
 shown=all.filter(p=>(!only||likes.has(p.id))&&[region,artist,year].every((s,i)=>!s.value||s.value===p[keys[i]])&&terms.every(t=>p.search.includes(t)))
 const rank=p=>featured.includes(p.id)?featured.indexOf(p.id):p.id+100
 if(!sort.selectedIndex)shown.sort((a,b)=>rank(a)-rank(b))
 if(sort.selectedIndex>1)shown.sort((a,b)=>((parseInt(a['year:'])||0)-(parseInt(b['year:'])||0))*(sort.selectedIndex===2?1:-1))
 saved.setAttribute('aria-pressed',only)
 count.textContent=shown.length+(only?' saved':'')+(shown.length===1?' poster':' posters')+(shown.length===all.length?'':' of '+all.length)
 clearBtn.hidden=!(only||q.value||year.value||artist.value||region.value)
 empty.hidden=!!shown.length;empty.textContent=only&&!likes.size?'Select the heart on a poster to save it here.':'No posters match these filters.'
 grid.replaceChildren()
 shown.forEach((p,i)=>{
 const a=el('article','',grid),b=el('button','',a),im=el('img','',b)
 b.className='card';im.alt=p['Catalog Num:'];im.loading=i<5?'eager':'lazy';im.src='art/'+p.id+'.jpg'
 const h=el('strong',title(p),b);el('span',p['year:']||'Undated',h);el('small',nameOf(p),b)
 b.onclick=()=>{view.showModal();show(i)}
 const fav=el('button','',a);fav.className='heart';heart(fav,p)
 })
}
const layouts=document.querySelectorAll('#columns button')
function setColumns(n){
 grid.classList.toggle('single',n===1)
 layouts.forEach((button,i)=>button.setAttribute('aria-pressed',i+1===n))
}
layouts.forEach((button,i)=>button.onclick=()=>{
 setColumns(i+1)
 try{localStorage.cartelesColumns=i+1}catch{}
})
try{setColumns(Number(localStorage.cartelesColumns)===1?1:2)}catch{}

view.addEventListener('click',event=>{
 if(!event.target.closest('img,button,aside'))view.close()
})
function show(i){
 index=(i+shown.length)%shown.length
 const p=shown[index];pos.textContent=(index+1)+' / '+shown.length
 full.src='art/'+p.id+'.jpg';full.alt=title(p)+' • '+nameOf(p)
 zoom(false);info.replaceChildren();info.scrollTop=0
 el('h2',title(p),info);el('p',nameOf(p),info)
 const dl=el('dl','',info)
 el('dt','Image resolution',dl)
 const high=Math.max(p.width,p.height)>=2000
 el('dd',p.width+' × '+p.height+' px'+(high?' · High resolution':''),dl)
 for(const [k,v] of Object.entries(p))if(k.endsWith(':')&&v&&k!=='artist:'){
 el('dt',k==='size hxw cm:'?'Height × width, cm':k[0].toUpperCase()+k.slice(1,-1),dl);el('dd',v,dl)}
 for(const [label,url] of [['Open full image ↗',full.src],['Docs Populi record ↗',p.source]]){
 if(!url)continue
 const link=el('a',label,el('p','',info));link.href=url;link.target='_blank';link.rel='noopener'}
}
function zoom(on){
 canvas.classList.toggle('zoom',on);zoomBtn.textContent=on?'Fit −':'Zoom +'
 full.style.width=on?Math.max(shown[index].width,full.clientWidth*2)+'px':''
 canvas.scrollTop=(canvas.scrollHeight-canvas.clientHeight)/2;canvas.scrollLeft=(canvas.scrollWidth-canvas.clientWidth)/2
}
full.onclick=zoomBtn.onclick=()=>zoom(!canvas.classList.contains('zoom'))
details.onclick=()=>info.hidden=!info.hidden
prev.onclick=()=>show(index-1);nextBtn.onclick=()=>show(index+1)
view.onkeydown=e=>{if(e.key==='ArrowLeft')prev.click();if(e.key==='ArrowRight')nextBtn.click()}
aboutBtn.onclick=()=>about.showModal()
saved.onclick=()=>{only=!only;render()}
clearBtn.onclick=()=>{form.reset();only=false;render()}
form.onsubmit=e=>e.preventDefault();form.oninput=render
fetch('catalog.json').then(r=>r.json()).then(rows=>{
 all=rows
 all.forEach(p=>p.search=norm([...Object.values(p),nameOf(p)].join(' ')))
 ;[region,artist,year].forEach((s,i)=>[...new Set(all.map(p=>p[keys[i]]).filter(Boolean))].sort((a,b)=>a.localeCompare(b)).forEach(v=>s.add(new Option(v,v))))
 render()
}).catch(e=>{count.textContent='Could not load the archive. Refresh to try again.';console.error(e)})
