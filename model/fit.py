"""Fits the win chance model to hist/, tests it one season at a time, and prints the numbers used in index.html (WM)."""
import json,glob,numpy as np,sys
from scipy.optimize import least_squares,minimize
from scipy.stats import norm
M=[]
for f in glob.glob('hist/*.json'):
    m=json.load(open(f));y=int(m['date'][:4])-(m['date'][5:7]<'06');I={q[0]:q for q in m['inns']}
    if 1 not in I or 2 not in I or 'DLS' in(m['sum'] or '') or 'esult' in(m['sum'] or '') or 'band' in (m['sum'] or ''): continue
    win=[t for t,w in m['teams'] if w]
    if len(win)!=1: continue
    tie='tied' in m['sum']
    B={1:[],2:[]}
    for p,b,r,w,sv,lim,tg,sq in m['balls']:
        if p in B and b is not None and lim==120: B[p].append((b,r,w))
    if len(B[1])<60 or len(B[2])<20: continue
    M.append(dict(lg=int(m['lg']=='21284'),y=y,B=B,tot=I[1][2],chase=.5 if tie else float(win[0]==I[2][1])))
print('matches',len(M),'chase win rate',np.mean([m['chase'] for m in M]),[ (l,np.mean([m['tot'] for m in M if m['lg']==l]),sum(m['lg']==l for m in M)) for l in(0,1)])
def states(ms,p):
    o=[]
    for i,m in enumerate(ms):
        last={}
        for b,r,w in m['B'][p]: last[b]=(b,r,w)
        for b in range(0,120,3):
            if b==0: o.append((i,m['lg'],120,0,0,m['tot'],m['chase']));continue
            if b in last: _,r,w=last[b];o.append((i,m['lg'],120-b,w,r,m['tot'],m['chase']))
    return np.array(o,float)
def Rf(th,b,w,lg):
    k=th[0]*np.where(lg==1,th[1],1);Z=np.cumsum(np.r_[0,np.exp(th[2:12])])  # Z by wickets in hand
    z=Z[(10-w).astype(int)]*np.where(lg==1,th[1],1);z=np.maximum(z,1e-6)
    return z*(1-np.exp(-k*b/z))
def fit(ms):
    S=states(ms,1);S=S[S[:,3]<10];lg,b,w,r,T=S[:,1],S[:,2],S[:,3],S[:,4],S[:,5]
    g=least_squares(lambda t:np.r_[Rf(t,b,w,lg)-(T-r),.6*(t[2:12]-np.log(30))],np.r_[1.5,.93,np.full(10,np.log(30))]).x
    res=T-r-Rf(g,b,w,lg);q=least_squares(lambda v:(abs(v[0])*b+abs(v[1])*b*b)-res**2,[1.5,.03],loss='soft_l1',f_scale=300).x
    sd=lambda b:np.sqrt(abs(q[0])*b+abs(q[1])*b*b)
    y1=1-S[:,6]
    def P1(v,b,w,r,lg): return norm.cdf((r+Rf(g,b,w,lg)-v[0]*Rf(g,np.full_like(b,120),np.zeros_like(b),lg))/np.sqrt((v[1]*sd(b))**2+v[2]**2))
    ll=lambda p,y:-np.mean(y*np.log(np.clip(p,1e-4,1))+(1-y)*np.log(np.clip(1-p,1e-4,1)))
    v1=minimize(lambda v:ll(P1(v,b,w,r,lg),y1),[1.,1.,25.],method='Nelder-Mead').x
    C=states(ms,2);C=C[C[:,3]<10]
    def P2(v,b,w,r,T,lg): 
        n=T+1-r;return np.where(n<=0,1,norm.cdf((v[0]*Rf(g,b,w,lg)-n+.5)/np.sqrt((v[1]*sd(b))**2+v[2]**2+1)))
    v2=minimize(lambda v:ll(P2(v,C[:,2],C[:,3],C[:,4],C[:,5],C[:,1]),C[:,6]),[1.,1.,3.],method='Nelder-Mead').x
    return g,q,v1,v2,P1,P2
if __name__=='__main__':
    out=[]
    yrs=sorted({(m['lg'],m['y']) for m in M})
    for h in yrs:
        tr=[m for m in M if(m['lg'],m['y'])!=h];te=[m for m in M if(m['lg'],m['y'])==h]
        g,q,v1,v2,P1,P2=fit(tr)
        A=states(te,1);A=A[A[:,3]<10];out+=[(1,x,p,1-x_[6]) for x,p,x_ in zip(A[:,2],P1(v1,A[:,2],A[:,3],A[:,4],A[:,1]),A)]
        C=states(te,2);C=C[C[:,3]<10];out+=[(2,x,p,x_[6]) for x,p,x_ in zip(C[:,2],P2(v2,C[:,2],C[:,3],C[:,4],C[:,5],C[:,1]),C)]
    o=np.array(out)
    for i in(1,2):
        z=o[o[:,0]==i];print('innings',i,'Brier',np.mean((z[:,2]-z[:,3])**2).round(3),'coin',.25)
        for lo,hi in((90,121),(60,90),(30,60),(0,30)):
            s=z[(z[:,1]>=lo)&(z[:,1]<hi)];print('  balls left',lo,hi,'Brier',np.mean((s[:,2]-s[:,3])**2).round(3),'favourite right',np.mean((s[:,2]>.5)==(s[:,3]>.5)).round(2))
    print('calibration');
    for lo in np.arange(0,1,.1):
        s=o[(o[:,2]>=lo)&(o[:,2]<lo+.1)];print('  %.1f-%.1f n=%d said %.2f happened %.2f'%(lo,lo+.1,len(s),s[:,2].mean(),s[:,3].mean()))
    g,q,v1,v2,P1,P2=fit(M);Z=np.cumsum(np.exp(g[2:12]))
    print(json.dumps(dict(k=round(g[0],4),lw=round(g[1],4),Z=[0]+[round(z,1) for z in Z],q=[round(abs(x),4) for x in q],v1=[round(x,4) for x in v1],v2=[round(x,4) for x in v2])))
    f=lambda p,*a:float(p(*[np.array([float(x)]) for x in a])[0])
    P=lambda b,w,r,l=0:round(P1(v1,*[np.array([float(x)]) for x in(b,w,r,l)])[0],3);Q=lambda b,w,r,T,l=0:round(P2(v2,*[np.array([float(x)]) for x in(b,w,r,T,l)])[0],3)
    print('par',Rf(g,np.array([120.,120.]),np.array([0.,0.]),np.array([0.,1.])),P(120,0,0),P(60,2,90),P(60,6,50),P(6,5,200),Q(120,0,0,170),Q(120,0,0,140),Q(60,3,85,170),Q(6,5,160,170),Q(1,9,169,170),Q(1,9,165,170),Q(120,0,0,158,1))
