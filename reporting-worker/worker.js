// Private report intake. Deploy only after configuring secrets and a private R2 bucket.
const enc = new TextEncoder();
const random = () => Array.from(crypto.getRandomValues(new Uint8Array(32)), x=>x.toString(16).padStart(2,'0')).join('');
const hash = async s => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(s))),x=>x.toString(16).padStart(2,'0')).join('');
const json = (x,status=200) => Response.json(x,{status,headers:{'Cache-Control':'no-store'}});
const html = (x,status=200) => new Response('<!doctype html><meta charset="utf-8"><meta name="referrer" content="no-referrer"><title>SC4 Icon Studio</title>'+x,{status,headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const email = s => typeof s==='string' && s.length<=254 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);
const safeName = s => typeof s==='string' && s.length>0 && s.length<=120 && !/[\\/\x00-\x1f]/.test(s);
export default {async fetch(req,env) {
  try {return await env.DESK.get(env.DESK.idFromName('desk')).fetch(req)}
  catch {return json({error:'Service unavailable'},503)}
}};
export class ReportDesk {
  constructor(ctx,env){this.ctx=ctx;this.env=env;this.store=ctx.storage}
  async limit(req) {
    const ip=req.headers.get('CF-Connecting-IP')||'unknown';
    const key='rate:'+await hash(ip)+':'+Math.floor(Date.now()/600000);
    return await this.store.transaction(async tx=>{let n=await tx.get(key)||0;if(n>=20)return false;await tx.put(key,n+1);return true});
  }
  async alarm() {
    const now=Date.now();
    for(const prefix of ['c:','r:','rate:']){
      let cursor;
      do {
        const entries=await this.store.list({prefix,limit:100,...(cursor?{startAfter:cursor}:{})});
        for(const [key,value] of entries){
          const expired=prefix==='rate:' ? Number(key.split(':').pop()) < Math.floor(now/600000)-1 : value.expires<now;
          if(expired){
            if(prefix==='r:')for(const file of value.keys||[])await this.env.FILES.delete(file.key);
            await this.store.delete(key);
          }
          cursor=key;
        }
        if(entries.size<100)break;
      }while(cursor);
    }
    await this.store.setAlarm(now+3600000);
  }
  async fetch(req) {
    if(!(await this.store.getAlarm()))await this.store.setAlarm(Date.now()+3600000);
    const u=new URL(req.url),p=u.pathname,origin=u.origin,env=this.env;
    if(!env.TURNSTILE_SECRET || !env.TURNSTILE_SITE_KEY || !env.RESEND_API_KEY || !env.GITHUB_TOKEN || !env.EMAIL_FROM)
      return json({error:'Service not configured'},503);
    if(req.method==='POST' && !await this.limit(req))return json({error:'Rate limit exceeded'},429);
    if(p==='/challenges' && req.method==='POST'){
      const id=random(),token=random();
      await this.store.put('c:'+id,{hash:await hash(token),verified:false,expires:Date.now()+900000});
      return json({id,token,url:origin+'/verify/'+id});
    }
    let m=p.match(/^\/challenges\/([a-f0-9]{64})$/);
    if(m && req.method==='GET'){
      const c=await this.store.get('c:'+m[1]);
      if(!c || c.expires<Date.now() || c.hash!==await hash((req.headers.get('Authorization')||'').replace(/^Bearer /,'')))return json({error:'Invalid session'},403);
      return json({verified:c.verified});
    }
    m=p.match(/^\/verify\/([a-f0-9]{64})$/);
    if(m){
      const c=await this.store.get('c:'+m[1]);if(!c || c.expires<Date.now())return html('Session expired.',410);
      if(req.method==='GET')return html('<h1>Verify your report</h1><form method="post"><div class="cf-turnstile" data-sitekey="'+esc(env.TURNSTILE_SITE_KEY)+'"></div><button>Verify</button></form><script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>');
      if(req.method==='POST'){
        const form=await req.formData();
        const check=await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify',{method:'POST',body:new URLSearchParams({secret:env.TURNSTILE_SECRET,response:String(form.get('cf-turnstile-response')||'')})});
        const result=await check.json();
        if(!result.success || result.hostname!==u.hostname || result.action) return html('Verification failed. Please try again.',400);
        c.verified=true;await this.store.put('c:'+m[1],c);return html('Verification complete. Return to SC4 Icon Studio.');
      }
    }
    if(p==='/reports' && req.method==='POST'){
      if(Number(req.headers.get('Content-Length')||0)>18000000)return json({error:'Too large'},413);
      const reader=req.body?.getReader();if(!reader)return json({error:'Empty body'},400);
      const chunks=[];let length=0;
      for(;;){const {value,done}=await reader.read();if(done)break;
        length+=value.length;if(length>18000000){await reader.cancel();return json({error:'Too large'},413)}chunks.push(value)}
      const buffer=new Uint8Array(length);let offset=0;for(const chunk of chunks){buffer.set(chunk,offset);offset+=chunk.length}
      const raw=new TextDecoder().decode(buffer);
      let body;try{body=JSON.parse(raw)}catch{return json({error:'Invalid JSON'},400)}
      const id=body.challenge_id,c=await this.store.get('c:'+id);
      if(!c || !c.verified || c.expires<Date.now() || c.hash!==await hash((req.headers.get('Authorization')||'').replace(/^Bearer /,'')))return json({error:'Invalid session'},403);
      const r=body.report,f=r?.fields||{};
      if(!['Bug Report','Feature Request','Question','Other'].includes(r?.type) || !['Low','Normal','High','Critical'].includes(f.Severity) ||
        !email(f['Email *']) || typeof f['Title *']!=='string' || !f['Title *'].trim() || f['Title *'].length>200 ||
        typeof f['Description *']!=='string' || !f['Description *'].trim() || Object.values(f).some(v=>typeof v!=='string'||v.length>16000) ||
        !Array.isArray(r.attachments) || r.attachments.length>12 || JSON.stringify(r.system||{}).length>4000 || typeof r.logs!=='string' || r.logs.length>16000)
        return json({error:'Invalid report'},400);
      let total=0,files=[];
      for(const a of r.attachments){
        if(!safeName(a.name)||typeof a.data!=='string'||a.data.length>7000000)return json({error:'Invalid attachment'},400);
        let bytes;try{bytes=Uint8Array.from(atob(a.data),x=>x.charCodeAt(0))}catch{return json({error:'Invalid attachment'},400)}
        const ext=a.name.split('.').pop().toLowerCase(),types={png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',gif:'image/gif',txt:'text/plain',log:'text/plain'};
        const sig=ext==='png'?bytes[0]===137&&bytes[1]===80:ext==='jpg'||ext==='jpeg'?bytes[0]===255&&bytes[1]===216:ext==='gif'?bytes[0]===71&&bytes[1]===73&&bytes[2]===70:true;
        if(!types[ext]||!sig||!bytes.length||bytes.length>5242880||(total+=bytes.length)>12582912)return json({error:'Invalid attachment'},400);
        files.push({name:a.name,type:types[ext],bytes});
      }
      const pending=random(),confirmation=random(),keys=[];
      for(let i=0;i<files.length;i++){
        const key='pending/'+pending+'/'+i;await env.FILES.put(key,files[i].bytes,{httpMetadata:{contentType:files[i].type}});keys.push({key,name:files[i].name,type:files[i].type});
      }
      const stored={report:{...r,attachments:[]},keys,confirmHash:await hash(confirmation),expires:Date.now()+86400000,state:'pending'};
      await this.store.put('r:'+pending,stored);
      const mail=await fetch('https://api.resend.com/emails',{method:'POST',headers:{Authorization:'Bearer '+env.RESEND_API_KEY,'Content-Type':'application/json'},body:JSON.stringify({from:env.EMAIL_FROM,to:[f['Email *']],subject:'Confirm your SC4 Icon Studio report',text:'Confirm your report within 24 hours: '+origin+'/confirm/'+pending+'?key='+confirmation})});
      if(!mail.ok){await this.store.delete('r:'+pending);for(const k of keys)await env.FILES.delete(k.key);return json({error:'Email delivery failed'},502)}
      await this.store.delete('c:'+id);return json({state:'confirmation_pending'});
    }
    m=p.match(/^\/confirm\/([a-f0-9]{64})$/);
    if(m){
      const key='r:'+m[1],r=await this.store.get(key);
      if(!r||r.expires<Date.now()||r.confirmHash!==await hash(u.searchParams.get('key')||''))return html('Invalid or expired confirmation.',410);
      if(r.state==='created')return html('Report already submitted.');
      if(req.method==='GET')return html('<h1>Confirm report</h1><p>Confirm to create the GitHub issue.</p><form method="post"><button>Confirm and submit</button></form>');
      if(req.method==='POST'){
        const claimed=await this.store.transaction(async tx=>{const v=await tx.get(key);if(v.state!=='pending')return false;v.state='creating';await tx.put(key,v);return true});
        if(!claimed)return html('Submission already in progress.',409);
        try{
          const f=r.report.fields;const lines=[...Object.entries(f).filter(([k,v])=>v && k!=='Email *').map(([k,v])=>'**'+k+'**: '+v),'**Type**: '+r.report.type,'**System**: '+JSON.stringify(r.report.system),'**Logs**:\n'+r.report.logs];
          // Attachments remain private. A maintainer can retrieve them by their stored reference.
          if(r.keys.length)lines.push('**Private attachment reference**: '+m[1]+' (retrieve from private R2 bucket)');
          const response=await fetch('https://api.github.com/repos/'+env.GITHUB_REPO+'/issues',{method:'POST',headers:{Authorization:'Bearer '+env.GITHUB_TOKEN,Accept:'application/vnd.github+json','User-Agent':'SC4IconStudio-ReportDesk','Content-Type':'application/json'},body:JSON.stringify({title:f['Title *'],body:lines.join('\n\n')})});
          if(!response.ok)throw new Error('GitHub failed');
          const issue=await response.json();r.state='created';r.issue=issue.html_url;await this.store.put(key,r);
          return html('Report submitted. <a href="'+esc(issue.html_url)+'">View issue</a>');
        }catch{r.state='pending';await this.store.put(key,r);return html('Issue creation failed. Please retry.',502)}
      }
    }
    return json({error:'Not found'},404);
  }
}
