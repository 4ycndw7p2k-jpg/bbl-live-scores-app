"""Saves ball-by-ball data for past BBL and WBBL matches into hist/."""
import json,subprocess,re,concurrent.futures as cf,datetime as dt,os,time
S='https://site.api.espn.com/apis/site/v2/sports/cricket/'
os.makedirs('hist',exist_ok=True)
def g(u,tries=3):
    for _ in range(tries):
        r=subprocess.run(['curl','-s','--compressed','-m','25',u],capture_output=True).stdout
        try:
            j=json.loads(r)
            if 'code' not in j: return j
        except Exception: pass
        time.sleep(.5)
def days(a,b,s): 
    a=dt.date.fromisoformat(a);b=dt.date.fromisoformat(b)
    while a<=b: yield a; a+=dt.timedelta(s)
R=[('8044',1324618,1324690),('8044',1386085,1386136),('8044',1443055,1443104),('8044',1493232,1493288),('8044',1545498,1545511),('21284',1442640,1442705),('21284',1494528,1494578),('21284',1543944,1543987)]
full={(l,i) for l,x,y in R for i in range(x,y)}
def match(p):
    l,i=p;f=f'hist/{l}_{i}.json'
    if os.path.exists(f): return
    s=g(f'{S}{l}/summary?event={i}',1)
    if not s or 'header' not in s or str(s['header']['league'].get('id'))!=l: return
    c=s['header']['competitions'][0]
    if c['status']['type']['state']!='post': return
    b=g(f'{S}{l}/playbyplay?event={i}&limit=400')
    if not b: return
    rows=[]
    for x in b['commentary']['items']:
        n=x.get('innings') or {};rows.append([x['period'],n.get('balls'),n.get('runs'),n.get('wickets'),x.get('scoreValue'),n.get('ballLimit'),n.get('target'),x['sequence']])
    json.dump(dict(id=i,lg=l,date=c['date'],sum=c['status'].get('summary'),teams=[(t['team']['id'],str(t['winner'])=='true') for t in c['competitors']],
      inns=[(q['period'],t['team']['id'],q['runs'],q['wickets'],q['overs'],q.get('target')) for t in c['competitors'] for q in t['linescores'] if q['isBatting']],balls=rows),open(f,'w'))
with cf.ThreadPoolExecutor(10) as x: list(x.map(match,sorted(full)))
print(len(full),len(os.listdir('hist')))
