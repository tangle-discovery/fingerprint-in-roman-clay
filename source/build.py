"""python3 build.py  : bakes the photographs if needed, puts everything in one file, prints its SHA-256."""
import base64,hashlib,os,subprocess,sys
h=os.path.dirname(os.path.abspath(__file__))
if '--bake' in sys.argv or not os.path.exists(h+'/baked/shape.json'): subprocess.check_call([sys.executable,h+'/bake.py'])
u=lambda n:'"data:image/jpeg;base64,'+base64.b64encode(open(f'{h}/baked/{n}.jpg','rb').read()).decode()+'"'
t=open(h+'/page.src.html',encoding='utf8').read().replace('/*SHAPE*/',open(h+'/baked/shape.json').read()).replace('/*IMG*/','{front:%s,back:%s,dent:%s}'%(u('front'),u('back'),u('dent')))
open(h+'/../index.html','w',encoding='utf8').write(t); print(len(t.encode()),'bytes',hashlib.sha256(t.encode()).hexdigest())
