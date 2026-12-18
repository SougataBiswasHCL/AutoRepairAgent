from engine import *
passed=0
for f in sorted((KB/'evaluation').glob('Before*')):
 r=repair(f.read_bytes()); expected=parse(f.with_name(f.name.replace('Before','After')).read_bytes()); actual=parse(r['candidate'].encode()) if r['candidate'] else None
 passed+=actual is not None and ET.tostring(actual)==ET.tostring(expected)
print(f'{passed}/100 exact synthetic candidate matches')
f=next((KB/'evaluation').glob('Before*')); root=parse(f.read_bytes());put(root,'Credit/LookupKey','UNKNOWN');assert repair(ET.tostring(root))['candidate'] is None
print('Unknown reference escalation passed')
