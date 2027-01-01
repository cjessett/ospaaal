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
// Only link to completed exports. New catalog entries stay original-only by default.
const enhancedIds=new Set([1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,52,53,54,56,57,59,60,61,62,64,65,66,67,68,69,70,71,72,74,75,76,77,80,82,83,84,85,86,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,123,124,125,127,129,131,132,133,134,135,137,139,140,141,142,143,144,145,147,148,149,150,151,152,153,155,156,157,158,159,160,162,163,164,166,167,168,169,170,171,172,173,174,176,177,178,179,180,181,182,183,184,185,187,188,191,192,194,195,197,198,199,200,202,203,204,205,206,207,209,210,211,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235,237,238,239,240,241,242,243,244,245,246,247,248,249,250,251,252,253,254,256,257,258,259,260,261,262,263,264,265,266,267,268,269,270,272,273,274,275,276,277,278,279,280,281,282,284,285,286,287,288,289,290,291,292,293,294,295,296,297,298,299,300,301,303,304,305,306,308,310,311,312,313,315,317,318,319,320,321,322,323,325,326,328,329,330,331,333,334,336,337,339,340,342,343,344,345,346,348,350,351,352,353,356,357,358,359,360,361,363,364,365,366,368,371,372,375,378,379,380,384,385,386,387,388,389,393,395,397,401,402,403,404,407,408,410,411,412,413,414,415,416,417,418,419,420,421,422,423,424,425,427,428,429,430,431,432,434,435,437,438,439,440,442,443,444,445,447,448,449,451,452,455,456,457,458,459,461,462,463,464,466,468,469,470,472,476,477,478,479,481,483,484,485,487,488,489,490,491,492,493,494,495,496,498,499,501,504,505,506,508,510,511,512,515,516,517,518,521,522,523,524,525,526,527,528,531,532,534,535,536,537,538,541])
function enhancedDownload(p){
 if(!enhancedIds.has(p.id))return
 const scale=[1,178,226].includes(p.id)?8:6
 const box=el('div','',info)
 box.className='enhanced'
 const link=el('a','Download enhanced copy ↓',box)
 link.href='enhanced/'+p.id+'.webp'
 link.download='Carteles-'+p.id+'-enhanced-'+scale+'x.webp'
 el('small',scale+'× · '+(p.width*scale)+' × '+(p.height*scale)+' px · WebP',box)
 const note=p.id===178?'Reconstructed text and emblem.':p.id===226?'Reconstructed multilingual text and emblem.':p.id===1?'Restored lettering.':'Fine details may differ from the scan.'
 el('small','AI enlargement. '+note,box)
}
function show(i){
 index=(i+shown.length)%shown.length
 const p=shown[index];pos.textContent=(index+1)+' / '+shown.length
 full.src='art/'+p.id+'.jpg';full.alt=title(p)+' • '+nameOf(p)
 zoom(false);info.replaceChildren();info.scrollTop=0
 el('h2',title(p),info);el('p',nameOf(p),info)
 enhancedDownload(p)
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
