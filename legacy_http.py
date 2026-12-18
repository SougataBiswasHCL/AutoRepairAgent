from config import load_config
from engine import *
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import html, base64, uuid
sessions={}
def esc(s): return html.escape(str(s))
PAGE='''<!doctype html><meta charset=utf-8><title>Galileo V3.2</title><style>body{font:15px Arial;background:#edf2f6;margin:0;color:#18364d}header{background:#174c70;color:white;padding:22px;font-size:24px}main{margin:24px auto;max-width:1100px;background:white;padding:25px}button{background:#174c70;color:white;padding:10px;border:0;border-radius:4px;margin:5px}pre{white-space:pre-wrap;background:#eef3f7;padding:12px;max-height:300px;overflow:auto}dialog{width:85%;max-width:1000px;border:1px solid #789;padding:24px}table{border-collapse:collapse;width:100%}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}textarea{width:95%}</style><header>Galileo / Mereca | Intelligent Payment Repair</header><main><p>Payment tracking / Outward repair — synthetic sandbox</p><h2>Payment intervention</h2><input type=file id=f accept=.xml onchange=run()><select id=mode><option>offline</option><option>vertex</option></select><button onclick=run()>AI Auto Repair Payment</button><button onclick=demo()>Load synthetic demo</button><p id=status></p><dialog id=d><h2>Post-repair recommendation</h2><div id=result></div><button onclick=decision('approve')>Approve candidate</button><button onclick=decision('reject')>Reject</button><button onclick=edit()>Edit / regenerate</button><button onclick=d.close()>Close</button><h3>Chat with repair agent</h3><input id=q placeholder="Ask about evidence or changes"><button onclick=chat()>Ask</button><pre id=answer></pre></dialog></main><script>let raw='',sid='',candidate='';const $=x=>document.getElementById(x);async function api(path,obj){let r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});let j=await r.json();if(j.error)throw Error(j.error);return j}async function demo(){raw=await (await fetch('/demo')).text();$('f').value='';$('status').textContent='Synthetic demo loaded';await run();}async function run(){try{if($('f').files.length)raw=await $('f').files[0].text();$('status').textContent='Repair running';let j=await api('/repair',{raw,mode:$('mode').value});sid=j.id;candidate=j.candidate||'';$('result').replaceChildren();for(let [title,value] of Object.entries({Recommendation:j.issues.length?'Escalate: '+j.issues.join('; '):'Review generated candidate before external validation',Validation:j.validation,Changes:j.changes,Evidence:j.matches.map(m=>({before:m.before,after:m.after,similarity:m.similarity,scenario:m.scenario})),Before:raw,After:candidate})){let h=document.createElement('h3');h.textContent=title;let p=document.createElement('pre');p.textContent=typeof value==='string'?value:JSON.stringify(value,null,2);$('result').append(h,p)}if(candidate){let a=document.createElement('a');a.textContent='Download repaired XML';a.download='AI_After_Repair.xml';a.href=URL.createObjectURL(new Blob([candidate],{type:'text/xml'}));$('result').append(a)}$('status').textContent='Repair analysis completed';$('d').showModal()}catch(e){$('status').textContent=e.message}}async function decision(action){try{$('answer').textContent=(await api('/decision',{sid,action})).message}catch(e){$('answer').textContent=e.message}}async function edit(){let revised=prompt('Edit input XML; it will be reprocessed under the same policy. Original transaction identity and amounts must remain unchanged.',raw);if(revised){try{let j=await api('/edit',{sid,raw:revised});raw=j.raw;$('f').value='';$('d').close();await run()}catch(e){$('answer').textContent=e.message}}}async function chat(){try{$('answer').textContent=(await api('/chat',{sid,q:$('q').value})).message}catch(e){$('answer').textContent=e.message}}</script>'''
class Handler(BaseHTTPRequestHandler):
 def send(self,data,typ='application/json'):
  self.send_response(200);self.send_header('Content-Type',typ);self.end_headers();self.wfile.write(data.encode())
 def do_GET(self):
  if self.path=='/demo': self.send((KB/'evaluation/Before_E1000.xml').read_text(),'text/xml')
  else: self.send(PAGE.replace('<option>vertex</option>', '<option selected>vertex</option>') if load_config()['app']['mode']=='vertex' else PAGE,'text/html')
 def do_POST(self):
  try:
   n=int(self.headers['Content-Length']); 
   if not 0<n<2000000: raise ValueError('Invalid request size')
   x=json.loads(self.rfile.read(n));
   if self.path=='/repair':
    j=repair(x['raw'].encode(),x['mode']); sid=uuid.uuid4().hex; sessions[sid]=(x['raw'],j); j=dict(j,id=sid)
   else:
    raw,r=sessions[x['sid']]
    if self.path=='/decision':
     if x['action'] not in ('approve','reject'): raise ValueError('Invalid decision')
     if x['action']=='approve' and not r['candidate']: raise ValueError('No valid candidate')
     with (BASE/'review_log.jsonl').open('a') as f: f.write(json.dumps({'id':x['sid'],'action':x['action'],'failure':r['failure'],'verified':False})+'\n')
     j={'message':'Review recorded; not a verified processing outcome or payment release.'}
    elif self.path=='/edit':
     a,b=parse(raw.encode()),parse(x['raw'].encode());
     for p in ['Txn/Amount','Txn/TxnReference','Txn/MTStatus','Debit/Amount','Debit/CurrencyCode','Credit/Amount','Credit/CurrencyCode','Credit/LookupKey']:
      if val(a,p)!=val(b,p): raise ValueError('Protected input changed: '+p)
     j={'raw':x['raw']}
    elif self.path=='/chat':
     if r['mode']=='vertex': j={'message':gemini('Answer as JSON with message key using only this synthetic repair evidence: '+json.dumps(r)+' Question: '+x['q'])['message']}
     else: j={'message':'Offline evidence summary: '+json.dumps({'failure':r['failure'],'changes':r['changes'],'issues':r['issues'],'matches':r['matches']},indent=2)}
    else: raise ValueError('Unknown endpoint')
   self.send(json.dumps(j))
  except Exception as e: self.send(json.dumps({'error':str(e)}))
if __name__=='__main__':
 cfg=load_config()['app']; print(f"Listening on {cfg['host']}:{cfg['port']}"); ThreadingHTTPServer((cfg['host'],cfg['port']),Handler).serve_forever()
