for(const genre of 'Mystery|Suspense|Adventure|Crime|Comedy|Dark comedy|Drama|Family|Romance|Horror|Thriller|Science fiction|Fantasy|Folklore|Historical fiction|Survival|Heist|Satire|Slice of life|Coming of age|Tragedy|Supernatural|Psychological thriller|Whodunit|Twist ending|Inspirational|Action|Western|Sports|Animal adventure|Absurdist|Fairy tale'.split('|'))$('genres').append(new Option(genre,genre))
$('writer').onchange=()=>{say($('writer').value==='gemini'?'Idea and writing prompts go to Google. Requires GEMINI_API_KEY. Use a free-tier project to avoid charges.':'Writing stays local.')}
let roomKey='',timer
$('room').onclose=()=>{roomKey='';clearTimeout(timer);$('monitor').pause()}
$('exitRoom').onclick=()=>$('room').close()
async function openRoom(id){
 clearTimeout(timer);roomKey=id
 const room=$('room'),video=$('monitor'),info=$('progress')
 video.pause();$('desk').hidden=true;$('roomTitle').textContent='Editor room';info.textContent='Opening…'
 if(!room.open)room.showModal()
 async function read(){
 try{
  const m=await request('/cutroom/'+id)
  if(roomKey!==id)return
  info.textContent=m.state
  if(/^(Failed|Interrupted|Script review)/.test(m.state)){
   act(info,'Open draft',()=>{room.close();return reopenStory(id)})
   return
  }
  if(m.state!=='Ready'){timer=setTimeout(read,2500);return}
  const q=m.q,beats=m.beats
  $('roomTitle').textContent=q.title;info.textContent=q.parentCut?'Saved as a new cut.':'Ready for review'
  $('desk').hidden=false;video.src=base(id)+'video.mp4'
  $('saveMp4').href=video.src;$('saveZip').href=base(id)+'package.zip'
  const copy=m.post.caption+'\n\n'+m.post.hashtags
  $('promo').textContent=copy+'\n\n'+m.post.posting
  $('copyPost').onclick=async()=>{await navigator.clipboard.writeText(copy);info.textContent='Copied'}
  $('editAll').onclick=()=>{room.close();reopenStory(id)}
  let selected=0,controls={}
  function pick(i,jump=true){
    selected=i;const b=beats[i]
    if(jump){video.pause();video.currentTime=b.start}
    Array.from($('takes').children).forEach((el,j)=>el.classList.toggle('pick',i===j))
    $('lineName').textContent='Shot '+(i+1)+' · '+q.speakers[i]+' · '+(b.end-b.start).toFixed(1)+'s'
    $('dialogue').value=b.text;$('selectors').replaceChildren()
    for(const [k,label] of Object.entries({voice:'Voice',tone:'Delivery',actor:'On screen',action:'Action',place:'Setting',obj:'Prop',shot:'Camera'})){
      const list=k==='actor'?q.names:m.options[k],select=add(add($('selectors'),'label',label),'select','')
      list.forEach((v,n)=>select.append(new Option(v||'None',k==='actor'?n:v)))
      select.value=k==='voice'?q.cast[i]:k==='tone'?(q.tones?.[i]||'auto'):b[k]
      controls[k]=select
    }
  }
  $('takes').replaceChildren()
  beats.forEach((b,i)=>{const btn=add($('takes'),'button',b.start.toFixed(1)+'s  ·  '+q.speakers[i]+'  ·  '+b.text);btn.onclick=()=>pick(i)})
  pick(q.sceneIndex||0,false)
  if(q.sceneIndex!=null){$('takes').children[selected].scrollIntoView({block:'nearest'});video.currentTime=beats[selected].start}
  async function save(redo){
    const data={index:selected,text:$('dialogue').value,redo}
    for(const [k,v] of Object.entries(controls))data[k]=k==='actor'?Number(v.value):v.value
    $('applyCut').disabled=$('retake').disabled=true
    try{const job=await request('/cutroom/'+id,data);openRoom(job.id)}
    catch(e){info.textContent=e.message}
    finally{$('applyCut').disabled=$('retake').disabled=false}
  }
  $('applyCut').onclick=()=>save(false);$('retake').onclick=()=>save(true)
 }catch(e){info.textContent=e.message}
 }
 await read()
}

