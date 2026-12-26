'use strict'
// Two human-placed anchors per photograph. Keep square corners inside the source.
let marks=[], cursor=null, currentGuide=0
function guide(){
  currentGuide=marks.length<2?0:1
  const g=ctx($('guide')),n=$('guide').width
  g.drawImage((currentGuide?state.selected:state.first).canvas,0,0,n,n)
  $('stage').textContent=currentGuide?'02  /  TODAY':'01  /  FIRST DAY'
  $('apply').disabled=marks.length!==4
  $('alignTitle').textContent=marks.length===4?'Both pairs marked':'Mark the '+(marks.length%2?'right':'left')+' eye'
  $('how').textContent=marks.length===4?'Apply to both photos, or start over.':'As seen on screen. Tap or use arrow keys and Enter.'
  for(const [x,y] of [...marks.slice(currentGuide*2),...(cursor?[cursor]:[])]){
    g.strokeStyle='#163e3f';g.lineWidth=7
    g.beginPath();g.arc(x*n,y*n,15,0,Math.PI*2);g.stroke()
    g.lineWidth=4;g.strokeStyle='#ffd89a';g.stroke()
  }
}
function mark(x,y){
  if(marks.length>=4)return
  const last=marks.at(-1)
  if(marks.length%2&&(x-last[0]<.08||Math.abs(y-last[1])>x-last[0])){
    $('how').textContent='Mark the other eye farther to the right, or start over.'
    return
  }
  cursor=null;marks.push([x,y]);guide()
}
$('guide').onclick=e=>{
  const rect=$('guide').getBoundingClientRect()
  mark((e.clientX-rect.left)/rect.width,(e.clientY-rect.top)/rect.height)
}
$('guide').onkeydown=e=>{
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Enter'].includes(e.key)||marks.length===4)return
  e.preventDefault()
  if(!cursor)cursor=[marks.length%2?.64:.36,.4]
  if(e.key==='Enter')return mark(...cursor)
  const k=['ArrowLeft','ArrowRight'].includes(e.key)?0:1
  cursor[k]=Math.max(.01,Math.min(.99,cursor[k]+(e.shiftKey?.04:.006)*(['ArrowRight','ArrowDown'].includes(e.key)?1:-1)))
  guide()
}
function startGuide(){marks=[];cursor=null;guide()}
$('align').onclick=()=>{startGuide();$('aligner').showModal()}
$('redo').onclick=startGuide
function params([x,y],[a,b]){
  const d=Math.hypot(a-x,b-y),theta=Math.atan2(b-y,a-x)
  const u=(x+a)/2,v=(y+b)/2
  const c=Math.cos(theta),s=Math.sin(theta)
  let minZoom=1
  for(const dx of [-.5,.5])for(const dy of [-.39,.61]){
    const xx=dx*c-dy*s,yy=dx*s+dy*c
    minZoom=Math.max(minZoom,xx/(xx>0?1-u:u),yy/(yy>0?1-v:v))
  }
  return {d,u,v,theta,minZoom}
}
$('apply').onclick=applyPoints
function applyPoints(){
  if(marks.length!==4)return
  const pair=[params(...marks.slice(0,2)),params(...marks.slice(2,4))]
  const spacing=Math.max(.29,...pair.map(p=>p.minZoom*p.d))*1.005
  if(spacing>.58||pair.some(p=>spacing/p.d>4)){
    $('how').textContent='Too much cropping. Restart with a centered face or try Side by side.'
    return
  }
  state.manual=pair.map(({u,v,theta,d},i)=>{
    const n=1200,c=square(n),g=ctx(c)
    g.translate(n*.5,n*.39);g.rotate(-theta);g.scale(spacing/d,spacing/d)
    g.imageSmoothingQuality='high'
    g.drawImage((i?state.selected:state.first).canvas,-u*n,-v*n,n,n)
    return c
  })
  $('aligner').close()
  state.split=true;$('undoAlign').hidden=false
  $('slider').value=500
  paint();note('Eyes aligned with your marks. The original photos are unchanged.')
}
function drawCard(){
  const g=ctx($('card'))
  const a=$('then').value,b=$('now').value
  $('save').disabled=Boolean(a&&b&&a>b)
  $('dateNotice').textContent=$('save').disabled?'First day must be on or before today.':''
  g.fillStyle='#fff8e9';g.fillRect(0,0,2000,2400)
  g.fillStyle='#183f3d';g.textAlign='center'
  function text(s,y,width,size,font='Georgia'){
    g.font=size+'px '+font
    while(g.measureText(s).width>width&&size>24){size-=2;g.font=size+'px '+font}
    g.fillText(s,1000,y,width)
  }
  g.fillStyle='#af451f';text('T H E N    /    N O W',170,1400,43,'Arial')
  g.fillStyle='#183f3d';text($('name').value.trim()||'Same Spot',420,1730,204)
  const pics=state.manual||[state.first.canvas,state.selected.canvas]
  for(let i=0;i<2;i++){
    const x=92+i*922
    g.drawImage(pics[i],x,540,894,894)
    g.font='italic 68px Georgia'
    g.fillStyle='#183f3d'
    const date=i?b:a
    g.fillText(date?new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(date+'T00:00:00Z')):(i?'Today':'First day'),x+447,1560,858)
  }
  g.strokeStyle='#b3451c';g.lineWidth=5;g.setLineDash([13,13])
  g.beginPath();g.moveTo(90,1700);g.lineTo(1910,1700);g.stroke();g.setLineDash([])
  text($('note').value.trim()||'Same eyes. Years apart.',1900,1770,91)
  const brand='S A M E   S P O T'+(state.sample?'   /   A I   S A M P L E':'')
  if($('qr').checked){
    const rows=window.GivingLink.rows
    const s=8,d=rows.length*s
    g.fillStyle='#fff';g.fillRect(90,1980,d,d)
    g.fillStyle='#103537'
    rows.forEach((row,i)=>Array.from(row).forEach((cell,j)=>{if(cell==='1')g.fillRect(90+j*s,1980+i*s,s,s)}))
    g.textAlign='left';g.font='italic 74px Georgia'
    g.fillText('Give another pet a first day',480,2092)
    g.font='48px Arial'
    g.fillText('Scan to support PetFinder.my',480,2180)
    g.fillStyle='#af451f';g.font='34px Arial'
    g.fillText(brand,480,2278)
  }else{
    g.fillStyle='#af451f';text('♥',2110,320,100,'Arial')
    g.fillStyle='#183f3d';text(brand,2270,1660,42,'Arial')
  }
}
$('make').onclick=()=>{
  if(!canPair())return
  drawCard();$('maker').hidden=true;$('finish').hidden=false;window.scrollTo(0,0)
}
for(const key of ['then','now','name','note','qr'])$(key).oninput=drawCard
$('save').onclick=()=>{
  if($('save').disabled)return
  $('card').toBlob(blob=>{
    if(!blob){$('dateNotice').textContent='Could not encode this PNG. Try another browser.';return}
    const url=URL.createObjectURL(blob)
    const a=el('a',{href:url,download:'Same-Spot.png'})
    document.body.append(a);a.click();a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),30000)
  },'image/png')
}
$('donate').onclick=()=>window.open(window.GivingLink.target,'_blank','noopener,noreferrer')
sample()
