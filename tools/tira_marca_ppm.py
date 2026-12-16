import cv2,numpy as np,sys,glob
P=12
def load(f): return cv2.imread(f)
def roi_at(im,A,dx,dy):
    h,w=im.shape[:2];bh,bw=A.shape;x0,y0=w//2-bw//2+dx,h//2-bh//2+dy
    return x0,y0
def hp(g): return g-cv2.GaussianBlur(g,(0,0),3)
def align(im,A):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);h,w=g.shape;bh,bw=A.shape
    x0,y0=w//2-bw//2-P,h//2-bh//2-P
    big=hp(g[y0:y0+bh+2*P,x0:x0+bw+2*P]);t=hp(A.astype(np.float32))
    r=cv2.matchTemplate(big,t,cv2.TM_CCORR_NORMED);_,mx,_,loc=cv2.minMaxLoc(r)
    return loc[0]-P,loc[1]-P,mx
def estimate(files,A=None,BW=240,BH=110):
    st=[]
    for f in files:
        im=load(f);h,w=im.shape[:2]
        if w!=900: continue
        dx,dy,s=(0,0,1) if A is None else align(im,A)
        if A is not None and s<0.3: continue
        x0,y0=w//2-BW//2+dx,h//2-BH//2+dy
        roi=cv2.cvtColor(im[y0:y0+BH,x0:x0+BW],cv2.COLOR_BGR2GRAY).astype(np.float32)
        bg=cv2.medianBlur(roi.astype(np.uint8),31).astype(np.float32)
        a=(roi-bg)/np.maximum(255-bg,1);a[(255-bg)<70]=np.nan;st.append(a)
    A2=np.nan_to_num(np.nanmedian(np.array(st),axis=0));A2=np.clip(A2,0,0.9);A2[A2<0.03]=0
    return A2,len(st)
def remove(f,A):
    im=load(f);h,w=im.shape[:2];s=w/900
    a0=A if w==900 else cv2.resize(A,(int(A.shape[1]*s),int(A.shape[0]*s)))
    dx,dy,sc=align(im,a0)
    if sc<0.2: return f,'sem marca',sc
    bh,bw=a0.shape;x0,y0=w//2-bw//2+dx,h//2-bh//2+dy
    roi=im[y0:y0+bh,x0:x0+bw].astype(np.float32);t=hp(a0.astype(np.float32))
    best=None
    for k in np.arange(0.6,1.8,0.1):
        a=np.clip(a0*k,0,0.92)[...,None];o=np.clip((roi-a*255)/(1-a),0,255)
        c=abs(float((hp(cv2.cvtColor(o.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32))*t).sum()))
        if best is None or c<best[0]: best=(c,k,o)
    im[y0:y0+bh,x0:x0+bw]=best[2].astype(np.uint8)
    m=cv2.dilate((a0>0.03).astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)*255;mask=np.zeros((h,w),np.uint8);mask[y0:y0+bh,x0:x0+bw]=m
    im=cv2.inpaint(im,mask,4,cv2.INPAINT_NS)
    cv2.imwrite(f,im,[cv2.IMWRITE_JPEG_QUALITY,88]);return f,round(best[1],1),round(sc,2)
if __name__=='__main__':
    if sys.argv[1]=='est':
        fs=sys.argv[2:];A,n=estimate(fs)
        for _ in range(2): A,n=estimate(fs,A)
        np.save(''+__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'ppm_alpha.npy')+'',A);cv2.imwrite('/tmp/alpha2.png',(A/A.max()*255).astype(np.uint8));print(n,A.max())
    else:
        A=np.load(''+__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'ppm_alpha.npy')+'')
        for f in sys.argv[2:]: print(remove(f,A))
