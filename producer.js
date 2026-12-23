let signalsNow=[],savedDrafts=[],suggestion=null
const payload=()=>({...values(),direction:$('directionSetting').value,story,model:$('model').value,sources:refs.map(x=>x.text).join(' ')})
const report=s=>$('progress').textContent=s
function bindProducer(id,cb){$(id).onclick=e=>action(e.currentTarget,async()=>{try{await cb()}catch(err){report(err.message);throw err}})}
async function reloadShelf(){
 savedDrafts=await api('/producer/library')
 $('shelf').replaceChildren(...savedDrafts.map((x,i)=>new Option(x.series,i)))
}
async function saveDraft(){
 const q=payload()
 await api('/producer/save',q);await reloadShelf();report('Saved '+q.series)
}
bindProducer('storeProject',saveDraft)
bindProducer('restore',async()=>{const o=savedDrafts[$('shelf').value];if(o){fill(o);paint();$('openings').replaceChildren();report('Opened '+o.series)}})
bindProducer('nextPart',async()=>{
 if(!$('continuity').value.trim())throw Error('Add or edit a recap first.')
 const current=payload()
 if(!current.series.trim())throw Error('Name the series first.')
 const episode=current.series+' · Part '+current.part
 await api('/producer/save',{...current,series:episode})
 $('structure').value='Serial'
 $('memory').value+='\nPart '+current.part+' — '+current.continuity
 $('part').value=Number(current.part)+1
 for(const id of ['topic','script','title','description','hook','continuity','revision'])$(id).value=''
 $('openings').replaceChildren();$('reviewNotes').textContent='';$('proposal').hidden=true
 story={};refs=[];plan=[];$('scenes').replaceChildren();$('sources').replaceChildren();update();await saveDraft()
 report('Previous part saved. Add the next brief or scan for a new angle.')
})
async function scanSignals(){
 report('Checking public regional search feeds…')
 const d=await api('/producer/trends',{});signalsNow=d.items
 const box=$('signalList');box.replaceChildren()
 node(box,'p',d.regions.join(' · ')+' / '+new Date(d.checked).toLocaleString()+' · ranked by region count, then recency. Search interest only.')
 for(const x of signalsNow){
  let b=node(box,'button',x.topic+' · '+x.countries.join(', '));b.title=x.published
  b.onclick=()=>{$('topic').value=x.topic;$('topic').dispatchEvent(new Event('input'));$('why').textContent='Selected search signal. Add an original premise or verified facts.'}
 }
 report('Signals ready.')
}
bindProducer('signals',scanSignals)
async function chooseSignal(){
 if($('genre').value!='fiction')throw Error('For factual drafts choose a topic and supply verified facts.')
 if(!signalsNow.length)await scanSignals()
 report('Matching current signals to the niche…')
 const before=$('topic').value
 const x=await api('/producer/pick',{...payload(),items:signalsNow})
 if(before!==$('topic').value)throw Error('Brief changed. Retry when ready.')
 const signal=signalsNow[Number(x.index)]
 $('why').textContent=signal.topic+' · '+signal.countries.join(', ')+' — '+x.reason
 $('topic').value=x.premise;$('topic').dispatchEvent(new Event('input'));report('Story angle ready.')
}
bindProducer('pick',chooseSignal)
bindProducer('learn',async()=>{
 const f=$('audFile').files[0];if(!f)throw Error('Choose a YouTube Studio CSV.')
 const body=new FormData();body.append('file',f)
 const d=await api('/producer/audience',body)
 $('audienceHint').value=d.kind+' · median '+d.metric+'\n'+d.groups.map(x=>x.label+' '+x.median+'% ('+x.count+' videos'+(x.count<3?', low sample':'')+')').join('\n')
 update()
})
function applyDraft(r){
 const old=$('script').value.split('\n').filter(x=>x.trim())
 story=Object.fromEntries(Object.entries(story).filter(([i])=>old[i]===r.lines[i]))
 $('script').value=r.lines.join('\n');$('title').value=r.title;$('description').value=r.description;$('continuity').value=r.continuity;$('hook').value=''
 plan=[];$('scenes').replaceChildren();$('openings').replaceChildren();$('proposal').hidden=true
 for(const hook of r.hooks){
  const b=node($('openings'),'button',hook)
  b.onclick=()=>{let a=$('script').value.split('\n');a[0]=hook;$('script').value=a.join('\n');delete story[0];plan=[];$('scenes').replaceChildren();update()}
 }
 update();report('Draft ready. Review speech, visuals and continuity.')
}
async function writeEpisode(revise=false){
 const q=payload()
 if(!looks[q.theme])throw Error('Select one of the six production styles.')
 if(revise&&!$('revision').value.trim())throw Error('Enter your edit notes first.')
 report('Writing with '+q.model+'…')
 const r=await api('/producer/write',{...q,revision:revise?$('revision').value:''})
 if(revise||q.script!==$('script').value||q.topic!==$('topic').value){
   suggestion=r;$('proposed').value=r.lines.join('\n');$('proposal').hidden=false;report('Compare the suggestion with your current draft.')
   $('proposal').scrollIntoView();return false
 }
 applyDraft(r);return true
}
bindProducer('revise',()=>writeEpisode(true))
$('acceptRewrite').onclick=()=>applyDraft({...suggestion,lines:$('proposed').value.split('\n').filter(x=>x.trim())})
$('discardRewrite').onclick=()=>$('proposal').hidden=true
async function inspectScript(reviewStory=true){
 const result=await api('/producer/check',{...payload(),reviewStory})
 $('reviewNotes').textContent=[result.review,...result.warnings,...result.plan.map((x,i)=>(i+1)+' · '+x.voice+' · '+x.delivery+' · '+x.pause+'s · '+x.effect)].join('\n')
 return result
}
bindProducer('storyCheck',()=>inspectScript())
bindProducer('autoCut',async()=>{
 if(!looks[$('theme').value]||$('genre').value!='fiction')throw Error('Choose fiction and a production style.')
 if($('script').value.trim())await api('/producer/save',{...payload(),series:'Backup '+new Date().toISOString()})
 $('directionSetting').value='Auto'
 await scanSignals();await chooseSignal()
 if(!await writeEpisode())return
 await inspectScript(false)
 await submit(payload())
})
bindProducer('suggestShot',async()=>{
 const i=$('sceneLine').value,line=$('script').value.split('\n').map(x=>x.trim()).filter(Boolean)[i]
 const x=await api('/producer/visual',{model:$('model').value,line,note:$('shotNote').value,modes:Array.from($('mode').options,o=>o.value)})
 if(i!==$('sceneLine').value)return
 $('shotReason').textContent=x.mode+' · '+x.reason+' '
 node($('shotReason'),'button','Apply shot').onclick=()=>{if(i!==$('sceneLine').value)return;story[i]=x.mode;update();$('previewFrame').click()}
})
reloadShelf()
api('/producer/voices').then(list=>{$('castIds').textContent=list.join(' · ');for(let v of list)if(!Array.from($('voice').options).some(o=>o.value===v))$('voice').add(new Option(v,v));let draft=JSON.parse(localStorage.getItem('studio-v3')||'{}');if(list.includes(draft.voice))$('voice').value=draft.voice})

