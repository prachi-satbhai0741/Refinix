# Continuation command transcript

[Outcomes and interpretation](forensic-crosscheck.md). Each PowerShell block starts at checkout root. Reads and temporary test fixtures only. The adapted shell test uses substitute functions for every service, network and package command. Do not substitute real commands. A first attempt using POSIX-style shim files hit a Git Bash initialization failure. Its assertions are excluded. The shell retry and adapted tests used separately approved execution after sandbox initialization failures. The Python source scan uses the locally available packages. The main scan records direct module definitions and selected calls, without evaluating repository code.

## Structural reader

```powershell
@'
import pathlib as p,subprocess,ast,json,re,collections,hashlib,plistlib
from html.parser import HTMLParser
import yaml,tinycss2
files=subprocess.check_output(['git','ls-files']).decode().splitlines()
class Inspect(HTMLParser):
 def __init__(self):
  super().__init__()
  self.ids=[];self.links=[];self.refs=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  for key in ('src','href','poster','action'):
   if key in a:self.links.append(a[key])
  for key in ('aria-controls','aria-labelledby','for','aria-describedby'):
   if key in a:self.refs.extend(a[key].split())
from urllib.parse import urlsplit,unquote
for name in files:
 f=p.Path(name)
 if f.suffix.lower() in ['.jpg','.jpeg','.ico','.icns','.png','.webm','.mp4','.pdf']:continue
 t=f.read_text(encoding='utf-8-sig')
 detail=''
 try:
  if f.suffix=='.py' or name.endswith('.spec'):
   a=ast.parse(t)
   compile(a,name,'exec')
   calls=collections.Counter(n.func.attr if isinstance(n.func,ast.Attribute) else n.func.id if isinstance(n.func,ast.Name) else 'other' for n in ast.walk(a) if isinstance(n,ast.Call))
   detail=' '.join(n.name for n in a.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)))+' | '+' '.join(sorted(calls.keys()&set("run Popen urlopen write_text write_bytes open unlink replace rmtree mkdir request system connect sendall dump load loads bind getenv get post hash_file".split())))
  if f.suffix in ['.yaml','.yml']:
   docs=list(yaml.safe_load_all(t));detail=' '.join(str(d.get('kind',list(d.get('jobs',{})))) for d in docs if isinstance(d,dict))
  if f.suffix=='.json':
   d=json.loads(t);detail=str(list(d)[:18]) if isinstance(d,dict) else str(len(d))
  if f.suffix=='.plist':plistlib.loads(f.read_bytes())
  if f.suffix in ['.html','.css']:
   h=Inspect()
   if f.suffix=='.html':h.feed(t);h.close()
   else:
    rules=tinycss2.parse_stylesheet(t,skip_whitespace=True,skip_comments=True)
    detail=str(len(rules))+' rules errors '+str([r.source_line for r in rules if r.type=='error'])
   links=h.links+re.findall(r"""url\(['"]?([^'"\)]+)""",t)
   missing=[];remote=[]
   for l in links:
    u=urlsplit(l)
    if u.scheme or u.netloc:
     remote.append(u.netloc);continue
    if u.path and not (f.parent/unquote(u.path)).exists():missing.append(u.path)
   detail+=str([len(h.ids),[k for k,v in collections.Counter(h.ids).items() if v>1],sorted(set(h.refs)-set(h.ids)),sorted(set(missing)),sorted(set(remote))])
 except Exception as e:detail='ERROR '+str(e)[:160]
 print(name+'\t'+str(len(t.splitlines()))+'\t'+detail)
'@ | python -X utf8 -B -
```

## Byte identity, lock entries, test methods and asset checks

```powershell
@'
from pathlib import Path
import subprocess,hashlib,collections,re,json,ast
files=subprocess.check_output(['git','ls-files']).decode().splitlines()
modes=collections.Counter()
for row in subprocess.check_output(['git','ls-files','-s']).decode().splitlines():
 header,name=row.split('\t',1)
 raw=Path(name).read_bytes()
 def match(b):return hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()==header.split()[1]
 mode='same' if match(raw) else 'CRLF' if match(raw.replace(b'\r\n',b'\n')) else 'different'
 modes[mode]+=1
 if mode=='different':print(name)
print(modes)
for name in files:
 if name.endswith('.lock') or 'requirements' in name and name.endswith('.txt'):
  t=Path(name).read_text('utf8').replace('\\\n',' ')
  rows=[x.strip() for x in t.splitlines() if x.strip() and not x.lstrip().startswith(('#','-'))]
  print(name,len(rows),sum('==' in s for s in rows),sum(bool(re.search(r'--hash=sha256:[a-f0-9]{64}',s)) for s in rows))
for name in files:
 if name.endswith('.py') and '/test_' in name:
  a=ast.parse(Path(name).read_text('utf-8-sig'))
  print('cases',name,sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(a)))
for name in files:
 if name.endswith('.html') and name.startswith('frontend/app/'):
  links=re.findall(r'(?:src|href)="/([^"]*)"',Path(name).read_text('utf8'))
  print(name,'missing',[l for l in links if not (Path('frontend/app')/l).exists()])
for name in files:
 if name.endswith(('.png','.jpg','.jpeg','.ico','.icns')):
  from PIL import Image
  with Image.open(name) as img: img.verify()
print('images ok')
'@ | python -B -
```

## JavaScript, shell, PowerShell and entitlement parsing

```powershell
@'
import pathlib as p,subprocess,plistlib,json,re,collections,sys
files=subprocess.check_output(['git','ls-files']).decode().splitlines()
counts=collections.Counter()
for f in files:
 a=p.Path(f)
 if a.suffix in ['.js','.cjs'] or a.suffix=='.html':
  parts=[a.read_bytes()] if a.suffix!='.html' else [s.encode() for s in re.findall(r'<script[^>]*>(.*?)</script>',a.read_text('utf8'),re.S|re.I) if s.strip()]
  for s in parts:
   r=subprocess.run(['node','--check','-'],input=s,capture_output=True)
   counts['JS']+=1
   if r.returncode:print(f,r.stderr[:180])
 if a.suffix in ['.sh','.command'] or a.name in ('refinix','pre-push','AppRun'):
  r=subprocess.run([r'C:\Program Files\Git\usr\bin\bash.exe','-n'],input=a.read_bytes().replace(b'\r\n',b'\n'),capture_output=True)
  counts['shell']+=1
  if r.returncode:print(f,r.stderr[:180])
 if f.startswith('qualification-artifacts/'):
  d=json.loads(a.read_bytes())
  print(a.name,d.get('release_accepted'),str(d.get('result'))[:100],list(d.get('workflows',{}))[:3] if isinstance(d.get('workflows'),dict) else len(d.get('workflows',[])))
print(counts)
b=p.Path('desktop/macos/entitlements.plist').read_bytes()
for x in [b,b.replace(b'--signing',b'signing')]:
 try: print(plistlib.loads(x))
 except Exception as e:print(type(e),e)
'@ | python -B -
$e=$null;[void][System.Management.Automation.Language.Parser]::ParseFile((Resolve-Path scripts/qualify-ocr-worker.ps1),[ref]$null,[ref]$e);$e.Count
```

## Read-only shell parse retry

```powershell
@'
import subprocess,pathlib
for name in ['.githooks/pre-push','.github/actions/refinix-apt/install.sh','deploy/k3s/checks/inference-in-pod.sh','deploy/k3s/host/aegisforge-guard.sh','desktop/linux/AppRun','desktop/setup-macos.command','scripts/build-site.sh','scripts/install-hooks.sh','scripts/refinix','scripts/setup-branch-protection.sh']:
 print(name,subprocess.run([r'C:\Program Files\Git\usr\bin\bash.exe','--noprofile','--norc','-n'],input=pathlib.Path(name).read_bytes().replace(b'\r\n',b'\n')).returncode)
'@ | python -I -B -
```

## C07 committed-byte comparison

```powershell
@'
import subprocess, pathlib as p, tempfile,sys,json,hashlib
files=subprocess.check_output(['git','ls-files','fixtures/c07']).decode().splitlines()
with tempfile.TemporaryDirectory() as tmp:
 for f in files:
  out=p.Path(tmp)/f
  out.parent.mkdir(parents=True,exist_ok=True)
  out.write_bytes(subprocess.check_output(['git','show','HEAD:'+f]))
 base=p.Path(tmp)/'fixtures/c07'
 for k,v in json.loads((base/'provenance.json').read_bytes())['files'].items():
  x=(p.Path('fixtures/c07')/k).read_bytes()
  print(k,x==(base/k).read_bytes(),hashlib.sha256(x.replace(b'\r\n',b'\n') if k.endswith(('.py','.txt','.json')) else x).hexdigest()==v['sha256'])
 subprocess.run([sys.executable,'-B','-m','unittest','test_fixtures'],cwd=base)
'@ | python -B -
```

## Worker descriptor, manifest keys and development markup

```powershell
@'
import io,tarfile,json,runpy,hashlib,contextlib
read=runpy.run_path('scripts/image-digests.py')['_oci']
for annotated in [False,True]:
 buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode='w') as t:
  def put(name,data):
   b=json.dumps(data).encode()
   h=hashlib.sha256(b).hexdigest()
   m=tarfile.TarInfo(name or 'blobs/sha256/'+h)
   m.size=len(b)
   t.addfile(m,io.BytesIO(b))
   return {'digest':'sha256:'+h,'size':len(b)}
  cfg=put('',{'architecture':'amd64','os':'linux'})
  cfg['mediaType']='application/vnd.oci.image.config.v1+json'
  man=put('',{'schemaVersion':2,'mediaType':'application/vnd.oci.image.manifest.v1+json','config':cfg,'layers':[]})
  man.update(platform={'architecture':'amd64','os':'linux'},mediaType='application/vnd.oci.image.manifest.v1+json')
  if annotated:man['annotations']={'org.opencontainers.image.title':'worker'}
  idx=put('',{'schemaVersion':2,'mediaType':'application/vnd.oci.image.index.v1+json','manifests':[man]})
  idx['mediaType']='application/vnd.oci.image.index.v1+json'
  put('index.json',{'schemaVersion':2,'manifests':[idx]})
 buf.seek(0)
 with tarfile.open(fileobj=buf) as t:print('annotated',annotated,'return',read(t,hashlib.sha256(buf.getvalue()).hexdigest()))
from fixtures.c07 import rehash
print('keys',len(rehash.files()),len(set(rehash.files())&set(json.loads((rehash.HERE/'provenance.json').read_bytes())['files'])))
from html.parser import HTMLParser
from pathlib import Path
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  if tag in ['img','script']:print(self.getpos(),tag,list(dict(attrs)))
Check().feed(Path('frontend/app/fixture.html').read_text('utf8'))
'@ | python -B -
```

## Display ordering and temporary website output

```powershell
@'
const src=require('fs').readFileSync('frontend/app/app.js','utf8')
const fn=src.slice(src.indexOf('async function loadStatus()'),src.indexOf('/* -----',src.indexOf('async function loadStatus()')))
let jobsResolve, count=0
const api=async p=>p==='/v1/status'?{version:++count,features:{}}:count===1?new Promise(r=>{jobsResolve=r}):{jobs:[]}
const $=s=>s==='c-computer-facts'
let lastStatus, capabilities, views=[]
const renderOverview=s=>views.push(s.version)
const ignore=()=>{}
const [renderReadyLine,renderSetupAction,openSetupOnce,renderSkill,afterStatus,renderComputerCard,renderEngineCard,renderModelsCard,renderModelChoiceNote,renderOllamaLine,renderUpdatesCard,renderOthersCard,renderWorkCard,renderCapabilityCard,renderAdvanced]=Array(15).fill(ignore)
const load=eval('('+fn+')')
;(async()=>{const first=load();await new Promise(setImmediate);await load();jobsResolve({jobs:[]});await first;console.log({views,current:lastStatus.version})})()
'@ | node -
@'
import sys,subprocess,tempfile,pathlib
p=pathlib.Path
src=p('scripts/build-site.sh').read_text('utf8').split("<<'PY'\n")[1].rsplit('\nPY',1)[0]
with tempfile.TemporaryDirectory() as t:
 out=p(t)/'site'
 subprocess.run([sys.executable,'-B','-',str(p.cwd()),str(out),''],input=src.encode(),check=True)
 print('pages',[(f.name,f.stat().st_size) for f in out.glob('*.html')])
 assert all(f.read_bytes()==(p('frontend/design/assets')/f.name).read_bytes() for f in (out/'assets').iterdir())
'@ | python -B -
```

## Historical evidence read

```powershell
@'
from backend.contracts import qualification as q
from pathlib import Path
import json
for f in Path('qualification-artifacts').rglob('*.json'):
 if 'artifact_version' not in json.loads(f.read_bytes()):continue
 try:print(f.name,q.read(f).release_accepted)
 except Exception as e:print(type(e),str(e)[:200])
'@ | python -B -
```

## Embedded website builder and corrected module checks

```powershell
@'
import sys,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
from scripts import test_build_site
for f in Path('frontend/app').glob('*.js'):
 print(f,subprocess.run(['node','--input-type=module','--check','-'],input=f.read_bytes()).returncode)
run=subprocess.run
def export(args,**kw):
 assert args[0]=='sh'
 source=Path(args[1]).read_text('utf8').split("<<'PY'\n")[1].rsplit('\nPY',1)[0]
 return run([sys.executable,'-B','-',str(Path(args[1]).parent.parent),args[2],args[3] if len(args)>3 else ''],input=source,**kw)
with patch('subprocess.run',export):
 unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(test_build_site))
'@ | python -X utf8 -B -
```

## Windows command stubs for launch and CI retries

```powershell
@'
import sys,subprocess,tempfile,os
from pathlib import Path
from unittest.mock import patch
import unittest,shlex
from scripts import test_refinix_launcher as launcher,test_ci_apt as apt
bash=r'C:\Program Files\Git\usr\bin\bash.exe'
run=subprocess.run
def sh(text,env=None):
 for i in range(4):
  r=run([bash,'--noprofile','--norc','-s'],input=text,text=True,env=env,capture_output=True)
  if r.returncode!=3221225794:break
 return r
for f in ['.githooks/pre-push','scripts/setup-branch-protection.sh']:
 print(f,sh('set -n\n'+Path(f).read_text()).returncode)
def adapt(args,**kw):
 env=kw['env']
 if args[0]==str(launcher.SCRIPT):
  fake=Path(env['HOME'])/'bin'
  code='PATH=/usr/bin\n'
  for n in ['uname','ip','systemctl','ipconfig','nc','open','sudo']:
   body=(fake/n).read_text() if (fake/n).is_file() else 'exit 99'
   code+=n+'() (\n'+body+'\n)\n'
  for n in ['HOME','CALLS']:
   p=Path(env[n]).as_posix()
   code+=n+'='+shlex.quote('/'+p[0].lower()+p[2:])+'\n'
  return sh(code+'set -- start\n'+launcher.SCRIPT.read_text(),env={**os.environ,**{k:v for k,v in env.items() if k.startswith('REFINIX_')}})
 assert args==['bash',str(apt.SCRIPT)]
 py=shlex.quote(sys.executable.replace('\\','/'))
 code='PATH=/no-external-commands\n'
 for n in ['timeout','sudo','apt-get']:
  fake=Path(env['APT_TEST_LOG']).parent/n
  body=apt.FAKE.replace('name = pathlib.Path(sys.argv[0]).name','name = '+repr(n)).replace('os.execvp(sys.argv[3], sys.argv[3:])','sys.exit(0)').replace('os.execvp(sys.argv[1], sys.argv[1:])','sys.exit(0)')
  fake.write_text(body)
  code+=n+'() {\n'+py+' '+shlex.quote(fake.as_posix())+' "$@" || return $?\n'
  if n=='timeout':code+='shift 2\nsudo "$@"\n'
  if n=='sudo':code+='if [[ "$1" != python3 ]]; then while [[ "$1" != apt-get ]]; do shift; done; shift; apt-get "$@"; fi\n'
  code+='}\n'
 return sh(code+apt.SCRIPT.read_text(),env={**os.environ,**{k:v for k,v in env.items() if k.startswith('APT_TEST') or k=='PACKAGES'}})
with patch('subprocess.run',adapt):
 for mod in [launcher,apt]:unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(mod))
'@ | python -B -
```
