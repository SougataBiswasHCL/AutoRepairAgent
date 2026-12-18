from engine import *
import csv, random
SCENARIOS={'CREDIT_PARTY':{'Credit/Id':'account','Credit/BIC':'bic','Credit/Name':'name'},'BENEFICIARY':{'Credit/Name':'name','Credit/Address1':'address'},'ACCOUNT_MAPPING':{'Credit/Id':'account'},'BIC_INVALID':{'Credit/BIC':'bic'},'METHOD_MISSING':{'Txn/MethodofPayment':'method'},'MANDATORY_ADDRESS':{'Credit/Address1':'address'},'ROUTING':{'Credit/BIC':'bic'},'DATE_CHARGE':{'Txn/ValueDate':'date','Txn/DetailsOfCharge':'charge'},'MULTIPLE':{'Credit/Id':'account','Credit/BIC':'bic','Txn/MethodofPayment':'method'}}
COUNTS=[200,150,150,100,100,100,75,75,50]
def generate():
 KB.mkdir(exist_ok=True); (KB/'rules.json').write_text(json.dumps(SCENARIOS,indent=2)); db=sqlite3.connect(KB/'reference.sqlite'); db.executescript('drop table if exists accounts; create table accounts(lookup text,account text,bic text,name text,address text,currency text,active int);')
 for i in range(1500): db.execute('insert into accounts values(?,?,?,?,?,?,?)',(f'KEY{i:04}',f'ACCT{i:04}',f'DEMOZZ{i%100:02}XXX',f'Fictional customer {i%500:03}',f'Demo street {i%500}', 'USD' if i%2==0 else 'EUR',1))
 db.commit(); db.close(); cases=[]
 for split,count in [('historical',1000),('evaluation',100)]:
  folder=KB/split; folder.mkdir(exist_ok=True); cats=[k for k,n in zip(SCENARIOS,COUNTS) for _ in range(n)]; random.Random(42).shuffle(cats)
  for j in range(count):
   i=j if split=='historical' else 1000+j; cat=cats[j]; cur='USD' if i%2==0 else 'EUR'; msg='pain.001.001.03' if i%3 else 'pacs.009.001.08'; cid=f'{split[:1].upper()}{i:04}'; r=ET.Element('MTBERACAMESSAGE'); p=ET.SubElement(r,'PAYMENT')
   for group in ['Txn','Debit','Credit','AuditLogs']: ET.SubElement(p,group)
   for path,value in {'Txn/TxnReference':cid,'Txn/MTStatus':'15','Txn/STPProcessed':cat,'Txn/CableMsgType':msg,'Txn/Amount':str(10000+i),'Txn/EntryDate':'20261218','Debit/Amount':str(10000+i),'Debit/CurrencyCode':cur,'Credit/Amount':str(10000+i),'Credit/CurrencyCode':cur,'Credit/LookupKey':f'KEY{i:04}'}.items(): put(r,path,value)
   ET.SubElement(p.find('AuditLogs'),'Log',Description='Synthetic failure '+cat)
   before=folder/f'Before_{cid}.xml'; after=folder/f'After_{cid}.xml'; before.write_bytes(ET.tostring(r)); sig=signature(r)
   values={'account':f'ACCT{i:04}','bic':f'DEMOZZ{i%100:02}XXX','name':f'Fictional customer {i%500:03}','address':f'Demo street {i%500}','method':'BKP','date':'20261218','charge':'SHA'}
   for path,k in SCENARIOS[cat].items(): put(r,path,values[k])
   after.write_bytes(ET.tostring(r));
   if split=='historical': cases.append({'id':cid,'before':str(before.relative_to(KB)),'after':str(after.relative_to(KB)),'signature':sig,'message':msg,'scenario':cat,'provenance':'synthetic'})
 (KB/'cases.json').write_text(json.dumps(cases,indent=2)); print('Generated 1000 historical and 100 evaluation pairs')
 for name,data in {'error_dictionary':{k:'Synthetic '+k for k in SCENARIOS},'status_dictionary':{'15':'Observed failure in supplied example; synthetic use','25':'Observed after approval; not set by engine'},'repair_patterns':SCENARIOS,'business_rules':{'scope':'Synthetic only','protected':['amount','currency','transaction reference','status'],'BKP':'Demo eligibility only'},'iso20022':{'versions':['pain.001.001.03','pacs.009.001.08'],'note':'Native XSD not supplied'},'xml_schema':{'root':'MTBERACAMESSAGE','note':'Internal schema not supplied'},'sop':{'steps':['Retrieve historical cases','Resolve exact reference','Apply allowed operations','Review candidate']},'feedback':[]}.items(): (KB/(name+'.json')).write_text(json.dumps(data,indent=2))
if __name__=='__main__': generate()
