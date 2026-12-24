"""Grokking casero (episodio ia04): una red de una capa interna aprende a sumar en un reloj de P horas.

Uso: python3 grokking_casero.py P fraccion_vista decaimiento semilla pasos      (episodio: 59 .5 1.0 1 20000; tarda 2-3 min)
Guarda dentro_*.json con la curva (paso, acierto entrenamiento, acierto prueba, perdida prueba, norma de los pesos),
el orden interior (parte de la energia de cada neurona en su onda principal) y los pesos en los pasos 450 y 12000.
Las curvas usadas en el video estan en casos_ia04.json.
"""
import sys,json,math,torch,numpy as np,time
P=int(sys.argv[1]);fr=float(sys.argv[2]);wd=float(sys.argv[3]);se=int(sys.argv[4]);N=int(sys.argv[5])
torch.set_num_threads(1);torch.manual_seed(se)
a,b=torch.meshgrid(torch.arange(P),torch.arange(P),indexing='ij');a=a.reshape(-1);b=b.reshape(-1);y=(a+b)%P
pi=torch.randperm(P*P);n=int(fr*P*P);tr,te=pi[:n],pi[n:]
X=torch.zeros(P*P,2*P);X[torch.arange(P*P),a]=1;X[torch.arange(P*P),P+b]=1
H=200
net=torch.nn.Sequential(torch.nn.Linear(2*P,H),torch.nn.ReLU(),torch.nn.Linear(H,P))
op=torch.optim.AdamW(net.parameters(),lr=1e-3,weight_decay=wd,betas=(.9,.98))
L=[];t=time.time();Q=[];G={}
for s in range(N+1):
    if s%50==0:
        with torch.no_grad():
            o=net(X);ok=(o.argmax(1)==y).float()
            W=net[0].weight[:,:P]; F=torch.fft.rfft(W,dim=1).abs()**2; F=F[:,1:].sum(0); F=F/F.sum()
            U=net[0].weight.detach().numpy();fa=np.abs(np.fft.rfft(U[:,:P],axis=1))[:,1:]**2;fb=np.abs(np.fft.rfft(U[:,P:],axis=1))[:,1:]**2
            en=fa.sum(1);Q.append((s,float(np.average(fa.max(1)/en,weights=en)),float((fa.argmax(1)==fb.argmax(1)).mean())))
            if s in (450,12000): G[s]=U.round(4).tolist()
            L.append((s,ok[tr].mean().item(),ok[te].mean().item(),torch.nn.functional.cross_entropy(o[te],y[te]).item(),sum((p**2).sum().item() for p in net.parameters())**.5,torch.sort(F,descending=True)[0][:5].sum().item()))
    l=torch.nn.functional.cross_entropy(net(X[tr]),y[tr]);op.zero_grad();l.backward();op.step()
json.dump(dict(P=P,fr=fr,wd=wd,se=se,curva=L,ondas=Q,G=G),open(f'dentro_{P}_{fr}_{wd}_{se}.json','w'))
f=lambda c,u:next((r[0] for r in L if r[c]>=u),None)
print(P,fr,wd,se,'%ds'%(time.time()-t),'entreno99',f(1,.99),'prueba50',f(2,.5),'prueba99',f(2,.99),'final',L[-1][1:],flush=True)
