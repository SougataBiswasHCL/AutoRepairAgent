import streamlit as st
import hashlib, json, uuid, datetime
from pathlib import Path
from config import load_config
from engine import repair, parse, val, gemini, KB
st.set_page_config(page_title='Galileo | Mereca', page_icon='🏦', layout='wide')
cfg=load_config()['app']
st.title('Galileo | Mereca — Intelligent Payment Repair')
st.caption('V3.3 Streamlit • Synthetic sandbox • No live payment execution')
with st.sidebar:
    st.header('Payment intervention')
    mode=st.radio('Execution mode',['offline','vertex'],index=int(cfg['mode']=='vertex'))
    st.caption('Offline: lexical retrieval and deterministic rules. Vertex: Gemini plan verification; authorized synthetic data only.')
    upload=st.file_uploader('Before Repair XML',type=['xml'])
    demo=st.button('Load synthetic demo',use_container_width=True)
    st.info('Repair runs automatically when a new file is selected.')
if demo:
    st.session_state.source=(KB/'evaluation/Before_E1000.xml').read_bytes()
    st.session_state.filename='Before_E1000.xml'
    st.session_state.upload_hash=hashlib.sha256(upload.getvalue()).hexdigest() if upload else None
elif upload:
    raw=upload.getvalue(); h=hashlib.sha256(raw).hexdigest()
    if h!=st.session_state.get('upload_hash'):
        st.session_state.source=raw; st.session_state.filename=upload.name; st.session_state.upload_hash=h
if 'source' not in st.session_state:
    st.info('Upload a synthetic failed payment XML or load the included demo.'); st.stop()
raw=st.session_state.source
key=(hashlib.sha256(raw).hexdigest(),mode)
def execute(data):
    with st.spinner('Retrieving historical evidence and repairing XML candidate...'):
        try: result=repair(data,mode)
        except Exception as e: result={'candidate':None,'issues':[str(e)],'changes':[],'matches':[],'failure':'Unknown','validation':'Not completed','mode':mode}
    st.session_state.result=result; st.session_state.run_id=uuid.uuid4().hex
    st.session_state.decision=None; st.session_state.chat=[]; st.session_state.show_review=True
if st.session_state.get('run_key')!=key:
    execute(raw); st.session_state.run_key=key
r=st.session_state.result
st.subheader('Payment tracking / Outward repair')
try:
    root=parse(raw)
    cols=st.columns(4)
    for c,label,path in zip(cols,['Transaction reference','Message type','Amount','Original status'],['Txn/TxnReference','Txn/CableMsgType','Txn/Amount','Txn/MTStatus']): c.metric(label,val(root,path) or '—')
except Exception: pass
st.write('Input:',st.session_state.filename)
if r['candidate']: st.success('Repaired XML candidate generated — external validation and authorization required.')
else: st.error('Escalation required: '+'; '.join(r['issues']))
cols=st.columns(3)
cols[0].metric('Fields changed',len(r['changes'])); cols[1].metric('Top historical match',f"{r['matches'][0]['similarity']}%" if r['matches'] else '—'); cols[2].metric('Mode',mode)
if r['candidate']: st.download_button('Download repaired XML candidate',r['candidate'],'AI_After_Repair.xml','application/xml')
def review():
    st.write('Review generated candidate before external validation.' if r['candidate'] else 'Escalate; no candidate available.')
    st.caption(r['validation'])
    a,b,c=st.tabs(['Field changes','Historical evidence','XML comparison'])
    with a:
        st.dataframe(r['changes'],use_container_width=True) if r['changes'] else st.write('No changes')
        for issue in r['issues']: st.error(issue)
    with b:
        st.dataframe([{k:m.get(k) for k in ['before','after','scenario','similarity']} for m in r['matches']],use_container_width=True)
    with c:
        x,y=st.columns(2); x.code(raw.decode('utf-8',errors='replace'),language='xml'); y.code(r['candidate'] or 'No candidate',language='xml')
    if st.session_state.decision: st.info('Review recorded: '+st.session_state.decision+' (not verified processing)')
    x,y=st.columns(2)
    for col,action in [(x,'Approve'),(y,'Reject')]:
        if col.button(action,disabled=bool(st.session_state.decision) or (action=='Approve' and not r['candidate']),key='decision_'+action):
            try:
                with Path(__file__).with_name('review_log.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps({'id':st.session_state.run_id,'action':action,'verified':False,'failure':r['failure'],'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
                st.session_state.decision=action; st.session_state.show_review=True; st.rerun()
            except OSError as e: st.error(str(e))
    with st.expander('Edit input and regenerate'):
        edited=st.text_area('Input XML',raw.decode('utf-8',errors='replace'),height=180,key='edit_'+st.session_state.run_id)
        if st.button('Regenerate'):
            try:
                old,new=parse(raw),parse(edited.encode())
                for p in ['Txn/Amount','Txn/TxnReference','Txn/MTStatus','Debit/Amount','Debit/CurrencyCode','Credit/Amount','Credit/CurrencyCode','Credit/LookupKey','Txn/CableMsgType']:
                    if val(old,p)!=val(new,p): raise ValueError('Protected input changed: '+p)
                st.session_state.source=edited.encode(); st.rerun()
            except Exception as e: st.error(str(e))
    st.subheader('Chat with repair agent')
    for q,a in st.session_state.chat: st.write('**Question:** '+q); st.write(a)
    with st.form('chat',clear_on_submit=True):
        q=st.text_input('Ask about the repair'); ask=st.form_submit_button('Ask')
    if ask and q.strip():
        try:
            evidence={k:r[k] for k in ['failure','changes','matches','issues','validation']}
            answer=gemini('Return JSON with message key. Explain only synthetic evidence, no new repair instructions: '+json.dumps(evidence)+' Question: '+q)['message'] if mode=='vertex' else 'Offline evidence summary: '+json.dumps(evidence,indent=2)
            st.session_state.chat.append((q,answer)); st.write(answer)
        except Exception as e: st.error(str(e))
if hasattr(st,'dialog'):
    @st.dialog('Post-repair recommendation',width='large')
    def dialog(): review()
    if st.session_state.pop('show_review',False) or st.button('Open recommendation dialog'): dialog()
else:
    st.subheader('Post-repair recommendation'); review()
