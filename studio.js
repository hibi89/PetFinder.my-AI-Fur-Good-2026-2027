'use strict'
const $ = id => document.getElementById(id)
const ranker=window.SameSpotRank
const state={first:null,recent:[],picks:[],selected:null,sample:true,busy:false,split:true,manual:null}
const el=(tag,name)=>Object.assign(document.createElement(tag),name||{})
const square=(size)=>el('canvas',{width:size,height:size})
const ctx=c=>c.getContext('2d')
const portrait=(image,x=0,y=0,width=image.width,height=image.height)=>{
  const edge=Math.min(width,height)
  const c=square(Math.min(1280,edge))
  const g=ctx(c)
  g.imageSmoothingQuality='high'
  g.fillStyle='#faf4e7'
  g.fillRect(0,0,c.width,c.height)
  g.drawImage(image,x+(width-edge)/2,y+(height-edge)/2,edge,edge,0,0,c.width,c.height)
  const mini=square(40),m=ctx(mini)
  m.imageSmoothingQuality='high'
  m.drawImage(c,0,0,40,40)
  const pixels=m.getImageData(0,0,40,40).data
  const gray=Uint8Array.from({length:1600},(_,k)=>Math.round(.299*pixels[k*4]+.587*pixels[k*4+1]+.114*pixels[k*4+2]))
  return {canvas:c,descriptor:ranker.describe(gray),flat:Math.max(...gray)-Math.min(...gray)<15}
}
function setBusy(value){
  state.busy=value
  for(const key of ['pickFirst','pickRecent','align','undoAlign','resetAll','make'])$(key).disabled=value
  $('strip').inert=value
}
function canPair(){return !!(state.first&&state.selected)}
function note(message){$('notice').textContent=message}
function clearEditor(){
  $('qr').checked=false
  $('name').value=state.sample?'Maple':''
  $('then').value=state.sample?'2023-06-17':''
  $('now').value=state.sample?'2026-06-17':''
  $('note').value=state.sample?'Still saving you the sunny spot.':''
}
function resetView(){
  $('slider').value=500
  state.manual=null
  state.split=true
  $('undoAlign').hidden=true
}
function choose(record){
  state.selected=record
  resetView()
  const n=state.picks.indexOf(record)
  for(const [i,b] of Array.from($('strip').children).entries())b.setAttribute('aria-pressed',i===n?'true':'false')
  if(!state.first)note('Add a first-day portrait to compare these photos.')
  else if(!record)note('Add at least one recent photo of the same pet.')
  else if(record.flat||state.first.flat)note('Very little detail. Try a clearer photo or mark the eyes.')
  else if(state.picks.length===1)note('One recent photo. Try Align eyes to refine your pair.')
  else if(n!==0)note('Your choice · Photo '+record.number+' of '+state.picks.length+'.')
  else if(state.picks[0].score-state.picks[1].score<.006)note('A close call. Tap the other photos to choose your favorite.')
  else note('Photo '+record.number+' leads on visual similarity. Tap another to compare.')
  if(state.sample&&record?.number===2){
    marks=[[.402,.295],[.598,.293],[.397,.249],[.620,.244]]
    applyPoints()
    note('Photo 2 ranks first. Sample eyes marked by hand.')
  }
  paint()
}
function refresh(){
  state.picks=state.recent.map((photo,i)=>({...photo,number:i+1,...(state.first?ranker.compare(state.first.descriptor,photo.descriptor):{score:0})})).sort((a,b)=>b.score-a.score||a.number-b.number)
  $('strip').replaceChildren()
  $('listTitle').textContent=!state.first||state.picks.length<2?'Recent photos':'Best matches'
  for(const [i,record] of state.picks.entries()){
    const b=el('button')
    b.title='Photo '+record.number+(state.first?' · Rank '+(i+1):'')
    b.setAttribute('aria-label',b.title)
    const c=square(160)
    ctx(c).drawImage(record.canvas,0,0,160,160)
    b.append(c,el('span',{textContent:String(record.number)}))
    b.onclick=()=>choose(record)
    $('strip').append(b)
  }
  $('sample').textContent=state.sample?'Maple · AI sample':'Your photos'
  choose(state.picks[0]||null)
}
function paint(){
  const g=ctx($('duo')),n=$('duo').width
  const valid=canPair(),split=state.split&&valid
  $('make').disabled=$('align').disabled=$('viewMode').disabled=state.busy||!valid
  $('viewMode').textContent=state.split?'Side by side':'Drag to compare'
  $('slider').hidden=$('seam').hidden=!split
  $('hint').textContent=!valid?'Waiting for photos':split?'Drag the thread':'Side by side'
  g.fillStyle='#f2eadb'
  g.fillRect(0,0,n,n)
  const [a,b]=state.manual||[state.first?.canvas,state.selected?.canvas]
  if(split){
    const t=Number($('slider').value)/1000
    $('seam').style.left=(100*t)+'%'
    $('slider').setAttribute('aria-valuetext',Math.round(100*t)+'% first day')
    g.drawImage(b,0,0,n,n)
    g.save();g.beginPath();g.rect(0,0,n*t,n);g.clip()
    g.drawImage(a,0,0,n,n);g.restore()
  }else{
    g.textAlign='center';g.fillStyle='#52685e';g.font='italic 41px Georgia'
    if(a)g.drawImage(a,0,n/4,n/2,n/2);else g.fillText('Add first day',n/4,n/2)
    if(b)g.drawImage(b,n/2,n/4,n/2,n/2);else g.fillText('Add today',3*n/4,n/2)
  }
}
$('slider').oninput=paint
$('viewMode').onclick=()=>{state.split=!state.split;paint()}
$('undoAlign').onclick=()=>{resetView();paint();note('Original square crops restored.')}
for(const [btn,key] of [['pickFirst','first'],['pickRecent','recent']]){
  $(btn).onclick=()=>$(key).click()
  $(key).onchange=async event=>{
    const files=Array.from(event.target.files)
    event.target.value=''
    if(!files.length||state.busy)return
    if(files.length>12)return note('Choose up to 12 recent photos at a time.')
    setBusy(true)
    try{
      const album=[]
      for(const [i,file] of files.entries()){
        if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>12_000_000)throw Error('Choose a JPEG, PNG or WebP up to 12 MB.')
        note('Reading photo '+(i+1)+' of '+files.length+' on this device…')
        const img=await createImageBitmap(file,{imageOrientation:'from-image'})
        try{
          if(img.width*img.height>32_000_000||Math.min(img.width,img.height)<40)throw Error('Use images up to 32 MP and at least 40 pixels on each side.')
          album.push(portrait(img))
        }finally{img.close()}
      }
      if(state.sample){
        state.sample=false;state.first=null;state.recent=[];clearEditor()
      }
      if(key==='first')state.first=album[0];else state.recent=album
      setBusy(false);refresh()
    }catch(error){
      setBusy(false);paint()
      note(error instanceof DOMException?'Could not read this file. Try a different image.':error.message)
    }
  }
}
async function sample(){
  setBusy(true)
  try{
    const img=new Image()
    img.src='./maple.png'
    await img.decode()
    const s=Math.floor(img.width/2)
    const frame=(x,y)=>portrait(img,x*s+2,y*s+2,s-4,s-4)
    state.first=frame(0,0)
    state.recent=[frame(0,1),frame(1,0),frame(1,1)]
    state.sample=true
    setBusy(false);refresh();clearEditor()
    openStudio()
  }catch(err){setBusy(false);paint();note('Sample unavailable. Add your own photos to begin.')}
}
function openStudio(){
  $('maker').hidden=false
  $('finish').hidden=true
  window.scrollTo(0,0)
}
$('back').onclick=openStudio
$('resetAll').onclick=sample
for(const key of ['about','data','why'])$(key).onclick=()=>{
  $('info').showModal()
  $('info').scrollTop=0
}
for(const element of document.querySelectorAll('.close'))element.onclick=()=>element.closest('dialog').close()
$('done').onclick=()=>$('info').close()
