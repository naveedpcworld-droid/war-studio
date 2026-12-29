import fs from 'node:fs';
const IDS = fs.readFileSync('__IDS__','utf8').split('\n').map(s=>s.trim()).filter(Boolean);
const OUT = '__OUT__'; const SB = __SB__;
fs.mkdirSync(OUT+'/sb',{recursive:true});
const NAME="war-studio youtube metadata";
const entry=(await listTaskSpaces()).find(s=>s.name===NAME);
const task = !entry ? await createTaskSpace(NAME) : entry.ownership==='user' ? await claimTaskSpace(NAME) : entry.ownership==='agentDelegatedToUser' ? await takeOverTaskSpace(NAME) : await useTaskSpace(NAME);
const page = task.page("p1");
if(!(await page.url()).includes('youtube.com')) await page.goto("https://www.youtube.com/");
const bad=i=>{ if(!fs.existsSync(`${OUT}/${i}.json`)) return true; try{const j=JSON.parse(fs.readFileSync(`${OUT}/${i}.json`,'utf8')); return !!j.error || (SB && !j.sb && j.playability==='UNPLAYABLE')}catch(e){return true} };
const todo = IDS.filter(bad).slice(0, __MAX__);
let ok=0;
for(let b=0;b<todo.length;b+=__BATCH__){
  if(b) await new Promise(r=>setTimeout(r,__DELAY__));
  const ids=todo.slice(b,b+__BATCH__);
  let res; try { res = await page.evaluate(async (ids)=>Promise.all(ids.map(async id=>{
    try{
      const r=await fetch(`/watch?v=${id}`); const reader=r.body.getReader(); const dec=new TextDecoder(); let s='';
      while(true){ const {done,value}=await reader.read(); if(done)break; s+=dec.decode(value,{stream:true});
        const i=s.indexOf('var ytInitialPlayerResponse = ');
        if(i>=0){ const e=[s.indexOf(';var meta',i),s.indexOf(';</script>',i)].filter(x=>x>0);
          if(e.length){ reader.cancel(); const p=JSON.parse(s.slice(i+30,Math.min(...e)));
            const vd=p.videoDetails||{}, mf=p.microformat?.playerMicroformatRenderer||{};
            return {id,title:vd.title,channel:vd.author,channel_id:vd.channelId,upload_date:(mf.uploadDate||mf.publishDate||'').slice(0,10).replace(/-/g,''),
              view_count:+vd.viewCount||null,duration:+vd.lengthSeconds||null,tags:vd.keywords||[],description:(vd.shortDescription||'').slice(0,3000),
              subs:(p.captions?.playerCaptionsTracklistRenderer?.captionTracks||[]).map(c=>c.languageCode+(c.kind==='asr'?'(auto)':'')),
              playability:p.playabilityStatus?.status||null, spec:p.storyboards?.playerStoryboardSpecRenderer?.spec||null,
              error: vd.videoId?undefined:('no videoDetails '+(p.playabilityStatus?.reason||''))};
          } } }
      return {id,error:'no player response'};
    }catch(e){ return {id,error:String(e).slice(0,150)} }
  })), ids); } catch(e){ console.log('batch fail, reload:', String(e).slice(0,80)); try{ await page.goto('https://www.youtube.com/'); await new Promise(r=>setTimeout(r,4000)); }catch(_){} continue; }
  await Promise.all(res.map(async keep=>{
    const spec=keep.spec; delete keep.spec;
    if(SB && spec){
      const parts=spec.split('|'); const base=parts[0]; keep.sb=[]; keep.sb_full=[];
      const grabLv=async(lv,maxSheets,spread,tag)=>{
        if(!parts[lv+1]) return [];
        const [w,h,count,cols,rows,interval,name,sigh]=parts[lv+1].split('#');
        const sheets=Math.ceil((+count)/((+cols)*(+rows)));
        let pick=[...Array(sheets).keys()];
        if(sheets>maxSheets) pick=spread?[...new Set([...Array(maxSheets).keys()].map(i=>Math.round(i*(sheets-1)/(maxSheets-1))))]:pick.slice(0,maxSheets);
        const got=await Promise.all(pick.map(async k=>{
          const url=base.replace('$L',String(lv)).replace('$N',name.replace('$M',String(k)))+'&sigh='+sigh;
          try{ const rr=await fetch(url); if(rr.ok){ const p=`${OUT}/sb/${keep.id}_L${lv}_${k}.jpg`; fs.writeFileSync(p,Buffer.from(await rr.arrayBuffer())); return p;} }catch(e){}
          return null; }));
        return got.filter(Boolean);
      };
      [keep.sb_full, keep.sb] = await Promise.all([grabLv(1,6,true,'full'), grabLv(2,4,true,'mid')]);        // 160x90 frames, 5x5 per sheet, 4 spread sheets
    }
    if(!keep.error) ok++;
    fs.writeFileSync(`${OUT}/${keep.id}.json`, JSON.stringify(keep));
  }));
}
console.log('processed',todo.length,'ok',ok,'remaining',IDS.filter(bad).length);
