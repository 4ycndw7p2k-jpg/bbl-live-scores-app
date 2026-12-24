"""Adds team logos to index.html, or (with a snapshot file) writes a preview page. Usage: build.py logos DIR | build.py preview SNAP OUT"""
import base64,json,re,sys
s=open('index.html').read()
if sys.argv[1]=='logos':
    ids=re.findall(r"(\d{6}):\['",s)
    s=re.sub(r'^const LOGOS=.*$',lambda m:'const LOGOS='+json.dumps({i:'data:image/png;base64,'+base64.b64encode(open(f'{sys.argv[2]}/{i}.png','rb').read()).decode() for i in ids})+';',s,flags=re.M)
    open('index.html','w').write(s)
else:
    snap=json.dumps(json.load(open(sys.argv[2])),separators=(',',':')).replace('<','\\u003c')
    s=re.sub(r'^const SNAP=null;$',lambda m:'const SNAP='+snap+';',s,flags=re.M)
    s=re.sub(r'<link rel="(manifest|apple-touch-icon|icon)"[^>]*>','',s)
    open(sys.argv[3],'w').write(s)
