import json,os,time
from http.server import BaseHTTPRequestHandler,HTTPServer
from threading import Thread
from urllib.request import urlopen as U

N=6000
E=enumerate
D=[y*8+x for y in range(8) for x in range(y%2,8,2)]
S=[chr(97+i%8)+str(i//8+1) for i in D]
I={i:j for j,i in E(D)}
A={(i,p):[(I[j],I.get(2*j-k) if 0<=k%8+2*x<8 else None)
 for x in (-1,1) for y in (-8,8) if p.isupper() or (y>0)==(p=='r')
 for j in [k+x+y] if 0<=k%8+x<8 and j in I]
 for i,k in E(D) for p in 'rRbB'}
START='r'*12+'.'*8+'b'*12

def gen(b,c):
 q=[];m=[];b=list(b);end=7 if c=='r' else 0
 def go(i,p,s,v):
  f=0
  for j,k in A[i,p]:
   x=b[j]
   if k!=None and b[k]=='.' and x!='.' and x.lower()!=c:
    f=1;b[i]=b[j]='.';b[k]=p
    w=v+1+2*x.isupper()
    if p==c and k//4==end:
     b[k]=c.upper();m.append((s+S[k],''.join(b),w,1))
    else:go(k,p,s+S[k],w)
    b[i]=p;b[j]=x;b[k]='.'
   elif not v and not m and x=='.':
    b[i]='.';b[j]=c.upper() if j//4==end else p
    q.append((s+S[j],''.join(b),0,b[j]!=p))
    b[i]=p;b[j]='.'
  if v and not f:m.append((s,''.join(b),v,0))
 for i,p in E(b):
  if p.lower()==c:go(i,p,S[i],0)
 return m or q

def opp(c):return 'b' if c=='r' else 'r'

def choose(b,c,h=0,t=0):
 T={};n=0
 def ab(b,c,h,t,d,a,z):
  nonlocal n
  if n>=N:raise EOFError
  n+=1
  key=b,c,h,t
  old=T.get(key)
  if old and old[0]>=d and (not old[2] or old[2]>0 and old[1]>=z or old[2]<0 and old[1]<=a):return old[1::2]
  m=gen(b,c)
  if not m:return t-10000,None
  if h>=40 or t>=400:return 0,None
  if d<=0 and not m[0][2]:
   return (1 if c=='r' else -1)*sum(V[i,p] for i,p in E(b))+2*len(m),None
  m.sort(key=lambda x:(x[0]==(old and old[3]),x[2],x[3]),reverse=True)
  g=-20000;lo=a
  for s,j,v,_ in m:
   r=-ab(j,opp(c),0 if v else h+1,t+1,max(0,d-1),-z,-a)[0]
   if r>g:g,j0=r,s
   a=max(a,g)
   if a>=z:break
  T[key]=d,g,1 if g>=z else -1 if g<=lo else 0,j0
  return g,j0
 j0=None
 try:
  for d in range(1,401):
   j0=ab(b,c,h,t,d,-20000,20000)[1]
   if j0 is None:break
 except EOFError:pass
 return j0,n

V={(i,p):(1 if p in 'rR' else -1)*(0 if p=='.' else 275 if p.isupper() else 100+5*y+12*(y==0))
 for i in range(32) for p in '.rRbB' for y in [i//4 if p=='r' else 7-i//4]}

def position(d):
 c=next((d[k] for k in ('turn','side','color','you') if k in d),'r')
 c='br'[str(c).lower() not in ('b','black','1')]
 b=d.get('board')
 h=d.get('halfmove',0);t=d.get('ply',0)
 if type(b)==str:
  if len(b)==64:b=''.join(b[i] for i in D)
  if len(b)==32 and set(b)<=set('.rRbB'):return b,c,h,t
 try:
  f,w,z=d['fen'].upper().split(':')
  assert f in ('W','R','B')
  b=['.']*32
  for r in w,z:
   p='rb'[r[0]=='B']
   for x in r[1:].split(','):
    if x:b[(int(x.lstrip('K'))-1)^28]=p.upper() if x[0]=='K' else p
  return ''.join(b),'rb'[f=='B'],h,t
 except Exception:pass
 if type(d.get('moves'))==list:
  b,c,h,t=START,'r',0,0
  for s in d['moves']:
   _,b,v,_=next(x for x in gen(b,c) if x[0]==s)
   c,h,t=opp(c),0 if v else h+1,t+1
  return b,c,h,t
 for k in ('position','state'):
  if type(d.get(k))==dict:return position(d[k])
 raise ValueError

class Handler(BaseHTTPRequestHandler):
 def reply(s,b):
  s.send_response(200);s.end_headers();s.wfile.write(b)
 def do_GET(s):s.reply(b'{"ok":true}')
 def do_POST(s):
  try:
   d=json.loads(s.rfile.read(int(s.headers['content-length'])))
   m=None if d.get('done') else choose(*position(d))[0]
  except Exception:m=None
  s.reply(json.dumps({'move':m}).encode())
 log_message=lambda *a:None

if __name__=='__main__':
 u=os.getenv('MAKEFUN_ENV_URL')
 if not u:raise SystemExit('Set MAKEFUN_ENV_URL')
 u=u.rstrip('/')
 s=HTTPServer(('',0),Handler)
 Thread(target=s.serve_forever,daemon=True).start()
 for w in (.25,.5,1,2,4,8,0):
  try:
   U(u+'/register',json.dumps({'port':s.server_port}).encode(),timeout=2).close()
   break
  except OSError:
   if not w:raise
   time.sleep(w)
 n=0
 while True:
  try:
   d=json.load(U(u+'/done',timeout=2))
   if d.get('done') if type(d)==dict else d:break
   n=0
  except Exception:
   n+=1
   if n>6:raise
  time.sleep(.5)
 s.shutdown()
