import subprocess, numpy as np, cv2, json, sys
from motor import render as R, config as C
vid=sys.argv[1]
j=json.load(open('jobs/sobrado1_cheia.json'))
plano=R.plano_transicoes(j,21,C.ctx_full())
du=j["duracoes"]; d=[du[str(i)] for i in range(1,21)]; d[0]=max(d[0],8.0); d.append(6.0)
st=[];t=0
for k,x in enumerate(d):
    st.append(t); t+=x-(plano[k][1] if k<len(plano) else 0)
w,h=360,640
pr=subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
fr=[]
while True:
    b=pr.stdout.read(w*h)
    if len(b)<w*h:break
    fr.append(np.frombuffer(b,np.uint8).reshape(h,w).astype(np.float32))
win=cv2.createHanningWindow((w,h),cv2.CV_32F)
D=[]
for a,b in zip(fr[:-1],fr[1:]):
    (dx,dy),r=cv2.phaseCorrelate(a,b,win); D.append((dx,dy,r))
D=np.array(D)
print("cena  ini-fim   vel(px/s@1080)  jitter(px/qd)  quadros~parados%  resp")
for i in range(20):
    s0=st[i]+ (plano[i-1][1] if i>0 else 0)+0.15; s1=st[i]+d[i]-(plano[i][1])-0.15
    a,b=int(s0*60),int(s1*60); seg=D[a:b]
    mv=np.hypot(seg[:,0],seg[:,1])*3   # 360→1080
    # jitter: resíduo do deslocamento p/ média móvel de 15 quadros
    k=15; ker=np.ones(k)/k
    sm=np.stack([np.convolve(seg[:,c],ker,mode='same') for c in (0,1)],1)[k:-k]
    res=np.hypot(*(seg[k:-k,:2]-sm).T)*3
    parado=(mv<0.05).mean()*100
    print(f"{i+1:3d}  {s0:5.1f}-{s1:5.1f}  {mv.mean()*60:8.1f}      {res.mean():6.3f} (p95 {np.percentile(res,95):5.2f})   {parado:5.1f}      {seg[:,2].mean():.2f}")
print("\ncena  residuo compensado/energia (cintilação)  | fluxo: escala/qd(x1e-4)")
for i in range(20):
    s0=st[i]+(plano[i-1][1] if i>0 else 0)+0.15; s1=st[i]+d[i]-plano[i][1]-0.15
    a,b=int(s0*60),int(s1*60)
    rs=[];sc=[]
    for q in range(a,b-1,3):
        f0,f1=fr[q],fr[q+1]
        dx,dy,_=D[q]
        M=np.float32([[1,0,-dx],[0,1,-dy]])
        w0=cv2.warpAffine(f0,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        sl=(slice(40,h-40),slice(40,w-40))
        gx=cv2.Sobel(f1,cv2.CV_32F,1,0);gy=cv2.Sobel(f1,cv2.CV_32F,0,1)
        en=np.hypot(gx,gy)[sl].mean()+1e-3
        rs.append(np.abs(w0-f1)[sl].mean()/en)
        # escala por fluxo óptico denso (Farneback): divergência média
        fl=cv2.calcOpticalFlowFarneback(f0.astype(np.uint8),f1.astype(np.uint8),None,0.5,3,21,3,5,1.1,0)
        xs=(np.arange(w)-w/2)[None,:]; ys=(np.arange(h)-h/2)[:,None]
        sc.append(((fl[...,0]*xs+fl[...,1]*ys)[sl].sum()/ (xs**2+ys**2).repeat(1,0).sum() if False else np.mean((fl[...,0]-fl[...,0].mean())*xs+(fl[...,1]-fl[...,1].mean())*ys)/np.mean(xs**2+ys**2)))
    sc=np.array(sc)
    print(f"{i+1:3d}  {np.mean(rs):.3f}   escala/qd {np.mean(sc)*1e4/3:6.2f}  dp {np.std(np.diff(sc))*1e4/3:5.2f}")
