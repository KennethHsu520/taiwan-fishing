import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R=np.random.default_rng(11)
def noise(n,b,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n)[:,None]**2+np.fft.fftfreq(n)[None]**2; f=np.sqrt(f)*n; f[0,0]=1
    a=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*f**(-b)).real; a-=a.mean(); return a/a.std()
def fibers(n,cnt,lmin,lmax,seed,w=1):
    r=np.random.default_rng(seed); k=3; im=Image.new('L',(n*k,n*k),0); d=ImageDraw.Draw(im)
    for _ in range(cnt):
        x,y=r.random(2)*n; a=r.random()*6.283; L=r.uniform(lmin,lmax); c=r.normal()*.04; p=[]
        for s in range(int(L/2)): p.append((x,y)); x+=2*np.cos(a); y+=2*np.sin(a); a+=c+r.normal()*.05
        v=int(r.uniform(90,255))
        for ox in(-n,0,n):
            for oy in(-n,0,n): d.line([((q[0]+ox)*k,(q[1]+oy)*k) for q in p],fill=v,width=int(w*k*r.uniform(.5,1.1))+1)
    return np.asarray(im.resize((n,n),Image.LANCZOS),float)/255
def save(rgb,f,q=82): Image.fromarray(np.clip(rgb+.5,0,255).astype('uint8')).save('img/'+f,quality=q,method=6)
def tint(base,l): return np.array(base,float)[None,None]*(1+l[...,None])
n=512
l=noise(n,1.5,1)*.007+noise(n,.55,2)*.0085; h=noise(n,1.1,3); g=(np.roll(h,1,0)-h)*.012
f=fibers(n,70,14,50,4,.7); f2=fibers(n,36,8,26,5,.8)
p=tint((243,236,220),l+g+f*.02-f2*.05); sp=noise(n,.2,6); p-=np.where(sp>3.6,16,0)[...,None]*np.array([.7,.9,1.2]); save(p,'paper.webp',93)
l=noise(n,1.2,21)*.0075+noise(n,.7,22)*.009; h=noise(n,1.25,23); g=(np.roll(h,1,0)-np.roll(h,1,1)*.4-h*.6)*.022
w=tint((227,217,197),l+g+fibers(n,40,6,20,24,1)*-.02); save(w,'wall.webp',92)
n=720
l=noise(n,1.6,31)*.006+noise(n,.6,32)*.006; a=fibers(n,340,30,130,33,.8); b=fibers(n,60,40,150,34,1.3); c=fibers(n,26,6,20,35,1.1)
s=tint((246,241,230),l+a*.026-b*.045-c*.1); s[...,2]-=b*4; save(s,'washi.webp',92)
W,H=780,1240; k=2
def leaves(seed,cx,cy,cnt,sz,ang,spread):
    r=np.random.default_rng(seed); im=Image.new('L',(W*k,H*k),0); d=ImageDraw.Draw(im)
    for t in range(3):
        a=ang+r.normal()*.25; x,y=cx+r.normal()*40,cy+r.normal()*40; pts=[]
        for i in range(cnt):
            x+=np.cos(a)*sz*.5; y+=np.sin(a)*sz*.5; a+=r.normal()*.07; pts.append((x*k,y*k))
            for sd in(-1,1):
                if r.random()<.2: continue
                b=a+sd*r.uniform(.5,1.15); L=sz*r.uniform(.7,1.2); wd=L*r.uniform(.15,.23); q=[]
                for u in np.linspace(0,1,14): q.append((u,np.sin(np.pi*u**.8)*wd))
                P=[(x+np.cos(b)*u*L-np.sin(b)*v,y+np.sin(b)*u*L+np.cos(b)*v) for u,v in q]+[(x+np.cos(b)*u*L+np.sin(b)*v,y+np.sin(b)*u*L-np.cos(b)*v) for u,v in q[::-1]]
                d.polygon([(px*k,py*k) for px,py in P],fill=int(r.uniform(190,255)))
        d.line(pts,fill=255,width=5)
    return im
def soft(im,b): return np.asarray(im.filter(ImageFilter.GaussianBlur(b*k)).resize((W,H),Image.LANCZOS),float)/255
A=soft(leaves(3,660,-60,13,78,2.3,1),8); B=soft(leaves(8,880,90,15,120,2.5,1),13); C=soft(leaves(15,-40,-70,10,130,.9,1),20)
sh=1-(1-A*.75)*(1-B*.6)*(1-C*.5)
yy,xx=np.mgrid[0:H,0:W].astype(float); u=(xx*np.cos(.42)+yy*np.sin(.42)); v=(-xx*np.sin(.42)+yy*np.cos(.42))
bar=np.exp(-((u-520)/13)**2)*.5+np.exp(-((v-250)/12)**2)*.45
sm=lambda e0,e1,x: (lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
frame=1-sm(-60,30,u)*(1-sm(900,1010,u))*sm(-230,-150,v)*(1-sm(620,740,v))
sh=np.clip(1-(1-sh)*(1-bar)*(1-frame*.55),0,1)*(1-sm(560,1200,yy))
a=np.clip(sh*.27,0,1); Image.fromarray(np.dstack([np.full_like(a,92),np.full_like(a,62),np.full_like(a,30),a*255]).round().astype('uint8'),'RGBA').resize((390,620),Image.LANCZOS).save('img/leaf.webp',quality=60,alpha_quality=100,method=6)
