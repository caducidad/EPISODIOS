"""La prueba casera de gi22 («Una máquina que completa lazos»): una red pequeña completa rosetas sintéticas de ocho partes
sobre un andamio de 560 líneas (70 órbitas de giro), a partir de un tercio de sus trazos. Compara la red libre, que decide
línea por línea, con la misma red promediando cada órbita. Escribe casos_gi22.json, que usa animar_gi22.py.
No reproduce el trabajo de Ugail y Mehmood (arXiv 2607.02573), solo ilustra su idea. Necesita torch; tarda unos 10 s.

    python3 rosetas_red.py          imprime las cifras del episodio (semilla fija) y escribe los casos
"""
import math, json, os, random, numpy as np, torch
torch.manual_seed(1); random.seed(1); np.random.seed(1); torch.set_num_threads(4)
A=16; R=[0.25,0.5,0.75,1.0]
E=[]; idx={}; orb=[]; esp=[]
clases=[('c',r,s) for r in range(4) for s in (1,2,3,5,6)]+[('l',r,s) for r in range(3) for s in (-2,-1,0,1,2)]
def ed(cl,a):
    t,r,s=cl
    return ((r,a%A),(r,(a+s)%A)) if t=='c' else ((r,a%A),(r+1,(a+s)%A))
O={}
for ci,cl in enumerate(clases):
    for a in range(A):
        e=ed(cl,a); idx[(ci,a)]=len(E); E.append(e); O.setdefault((ci,a%2),[]).append(len(E)-1)
orbs=list(O); omat=np.array([O[o] for o in orbs]); nE=len(E)
print('aristas',nE,'orbitas',len(orbs))
key={tuple(sorted(e)):i for i,e in enumerate(E)}
oid=np.zeros(nE,int)
for j,o in enumerate(omat): oid[o]=j
def espejo(j):
    (r1,a1),(r2,a2)=E[omat[j][0]]
    return oid[key[tuple(sorted(((r1,-a1%A),(r2,-a2%A))))]]
par=[espejo(j) for j in range(len(orbs))]
def cl(t,r,s,p): return [j for j,o in enumerate(orbs) if clases[o[0]]==(t,r,s) and o[1]==p]
def patron():
    S=set()
    p=random.randint(0,1); s=random.choice([5,6,3]); r=random.choice([2,3])
    S|=set(cl('c',r,s,p)); 
    r2=random.choice([x for x in range(3) if x!=r]); S|=set(cl('c',r2,random.choice([2,3,6]),random.randint(0,1)))
    k=min(r,r2); q=random.choice([1,2]); S|=set(cl('l',k,q,p))
    if random.random()<.5: S|=set(cl('l',random.choice([0,1,2]),0,random.randint(0,1)))
    if r==2 or random.random()<.4: S|=set(cl('l',2,random.choice([1,2]),1-p))
    if random.random()<.4: S|=set(cl('c',3,1,0))|set(cl('c',3,1,1))
    S|={par[j] for j in S}
    y=np.zeros(nE,np.float32)
    for j in S: y[omat[j]]=1
    return y
def entrada(y,falta):   # se ven 1-falta de los trazos de un tercio visible
    return y*(np.random.rand(nE)<0.35*(1-falta))
for NT in (300,1000,6000):
    print('=== ejemplos',NT)
    Ytr=np.stack([patron() for _ in range(NT)]); Yte=np.stack([patron() for _ in range(500)])
    net=torch.nn.Sequential(torch.nn.Linear(nE,384),torch.nn.ReLU(),torch.nn.Linear(384,384),torch.nn.ReLU(),torch.nn.Linear(384,nE))
    op=torch.optim.Adam(net.parameters(),1e-3); lf=torch.nn.BCEWithLogitsLoss()
    for ep in range(12*6000//NT if NT<6000 else 12):
        perm=np.random.permutation(len(Ytr))
        for i in range(0,len(perm),64):
            y=Ytr[perm[i:i+64]]; x=np.stack([entrada(v,0) for v in y]).astype(np.float32)
            l=lf(net(torch.tensor(x)),torch.tensor(y)); op.zero_grad(); l.backward(); op.step()
    def mide(P,Y):
        tp=(P*Y).sum(1); f=2*tp/(P.sum(1)+Y.sum(1)+1e-9)
        k=P[:,omat].sum(2); rot=((k>0)&(k<8)).sum(1)
        return f.mean(),rot.mean(),(rot==0).mean(),(P==Y).all(1).mean()
    sal={}
    for falta in (0,.3,.6):
        X=np.stack([entrada(v,falta) for v in Yte]).astype(np.float32)
        with torch.no_grad(): L=net(torch.tensor(X)).numpy()
        Pf=(L>0).astype(np.float32); Lo=L[:,omat].mean(2); Po=np.zeros_like(Pf)
        for j,o in enumerate(omat): Po[:,o]=(Lo[:,j]>0)[:,None]
        print('falta',falta,'libre F1 %.3f rotas %.2f simetricos %.3f perfectos %.3f'%mide(Pf,Yte),'| orbita F1 %.3f rotas %.2f sim %.3f perf %.3f'%mide(Po,Yte))
        if falta==0: sal=dict(X=X,Pf=Pf,Po=Po)
    k=sal['Pf'][:,omat].sum(2); rot=((k>0)&(k<8)).sum(1); ok=(sal['Po']==Yte).all(1)
    c=[i for i in range(500) if ok[i]]; c.sort(key=lambda i:-rot[i]); print('candidatos',[(i,int(rot[i])) for i in c[:8]])
    if NT==300: json.dump({'E':[[list(a),list(b)] for a,b in E],'R':R,'orbitas':omat.tolist(),'casos':[{'x':np.nonzero(sal['X'][i])[0].tolist(),'libre':np.nonzero(sal['Pf'][i])[0].tolist(),'orbita':np.nonzero(sal['Po'][i])[0].tolist(),'y':np.nonzero(Yte[i])[0].tolist(),'rotas':int(rot[i])} for i in c[:2]]},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'casos_gi22.json'),'w'))