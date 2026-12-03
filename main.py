import json,os
from urllib.request import Request,urlopen

N=22000
E=enumerate
D=[y*8+x for y in range(8) for x in range(y%2,8,2)]
S=[chr(97+i%8)+str(i//8+1) for i in D]
I={i:j for j,i in E(D)}
A={(i,p):[(I[j],I.get(2*j-k) if 0<=k%8+2*x<8 else None)
 for x in (-1,1) for y in (-8,8) if p.isupper() or (y>0)==(p=='r')
 for j in [k+x+y] if 0<=k%8+x<8 and j in I]
 for i,k in E(D) for p in 'rRbB'}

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

F={(0,9,18),(13,20,28),(18,24,25),(3,11,18),(13,22,31),(6,7,13)}
def opp(c):return 'b' if c=='r' else 'r'

def choose(b,c,h=0,t=0):
 T={};n=0;boards={};o=t
 killers={}
 def ab(b,c,h,t,d,a,z):
  nonlocal n
  if n>=N:raise EOFError
  n+=1
  key=b,c,h,t
  old=T.get(key)
  if old and old[0]>=d and (not old[2] or old[2]>0 and old[1]>=z or old[2]<0 and old[1]<=a):return old[1::2]
  if h>=40:return 0,None
  m=boards.get((b,c))
  if m is None:m=boards[b,c]=gen(b,c)
  if not m:return t-10000,None
  if t>=400:return 0,None
  if d<=0 and not m[0][2]:
   # Every legal move here advances the quiet clock.
   if h==39:return 0,None
   return (1 if c=='r' else -1)*evaluate(b)+len(m),None
  killer=killers.get(t,(0,0))
  m=sorted(m,key=lambda x:(x[0]==(old and old[3]),x[2],x[0]==killer[0],x[0]==killer[1],x[3]),reverse=True)
  g=-20000;lo=a
  for s,j,v,_ in m:
   r=-ab(j,opp(c),0 if v else h+1,t+1,max(0,d-1)+3*(t==o and not v and j.count('.')==29 and tuple(i for i,p in E(j) if p.isupper()) in F),-z,-a)[0]
   if r>g:g,j0=r,s
   a=max(a,g)
   if a>=z:
    if not v and s!=killer[0]:killers[t]=s,killer[0]
    break
  T[key]=d,g,1 if g>=z else -1 if g<=lo else 0,j0
  return g,j0
 j0=None
 try:
  for d in range(1,401):
   j0=ab(b,c,h,t,d,-20000,20000)[1]
   if j0 is None:break
 except EOFError:pass
 return j0,n

V={}
for i,k in E(D):
 x,y=k%8,k//8
 center=min(x,7-x)+min(y,7-y)
 for p in '.rRbB':
  rank=y if p=='r' else 7-y
  man=100+3*rank+9*(rank==6)+9*(rank==0)+min(x,7-x)
  V[i,p]=(1 if p in 'rR' else -1)*(0 if p=='.' else 158+4*center if p.isupper() else man)

dist=[[max(abs(a%8-b%8),abs(a//8-b//8)) for b in D] for a in D]
def evaluate(b):
 score=sum(V[i,p] for i,p in E(b))
 if b.count('.')>=27:
  red=[i for i,p in E(b) if p in 'rR']
  black=[i for i,p in E(b) if p in 'bB']
  if red and black and len(red)!=len(black):
   gap=sum(dist[i][j] for i in red for j in black)//(len(red)*len(black))
   score+=(1 if len(red)>len(black) else -1)*(24-4*gap)
 return score

letters=str.maketrans('bBwW','rRbB')
def position(d):
 board,side,quiet=d['position'].split()
 return board.translate(letters),side.translate(letters),int(quiet),d['plies']

def play(url):
 def post(path,body):
  req=Request(url+path,json.dumps(body).encode(),{'Content-Type':'application/json'})
  with urlopen(req,timeout=30) as reply:return json.load(reply)
 g={};attempt=None;errors=0
 while errors<4:
  try:
   if g.get('status')=='done':return
   if g.get('status')!='your_move':
    g=post('/game',{})
    continue
   game=g['game'];moves=g['legal_moves']
   if not moves:
    g=post('/resign',{'game':game})
    continue
   turn=game,g['plies']
   move=moves[0]
   if len(moves)>1 and turn!=attempt:
    try:
     best=choose(*position(g))[0]
     if best in moves:move=best
    except Exception:pass
   attempt=turn
   g=post('/move',{'game':game,'move':move})
   errors=0
  except Exception:
   errors+=1;g={}

if __name__=='__main__':
 url=os.getenv('MAKEFUN_ENV_URL')
 if url:play(url.rstrip('/'))
