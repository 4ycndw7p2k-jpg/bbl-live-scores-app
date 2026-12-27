"""Adds team logos to index.html, or (with a snapshot file, data keyed by league) writes a preview page. Usage: build.py logos DIR | build.py preview SNAP OUT"""
import base64,glob,json,os,re,sys
s=open('index.html').read()
if sys.argv[1]=='logos':
    s=re.sub(r'^const LOGOS=.*$',lambda m:'const LOGOS='+json.dumps({os.path.splitext(os.path.basename(f))[0]:f'data:image/{f[-4:].strip(".")};base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob(sys.argv[2]+'/*.*'))})+';',s,flags=re.M)
    open('index.html','w').write(s)
else:
    snap=json.dumps(json.load(open(sys.argv[2])),separators=(',',':')).replace('<','\\u003c')
    s=re.sub(r'^const SNAP=null;$',lambda m:'const SNAP='+snap+';',s,flags=re.M)
    s=re.sub(r'<link rel="(manifest|apple-touch-icon|icon)"[^>]*>','',s)
    open(sys.argv[3],'w').write(s)
