import numpy as np,glob,os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
def rd(f):
    b=np.fromfile(f,'S1');n=b.size//29;return np.array(b.reshape(n,29).view('S29').ravel().astype('S29')),n
def one(f):
    s=open(f,'rb').read().split();a=np.array(s,dtype='S10').astype(float).reshape(-1,3);return a
if __name__=='__main__':
    H=np.full((4000,4000),np.nan,'f4')
    with ProcessPoolExecutor(8) as e:
        for a in e.map(one,sorted(glob.glob('dgm/t/*.xyz'))):H[np.floor(a[:,1]-5430000).astype(int),np.floor(a[:,0]-497000).astype(int)]=a[:,2]
    print(np.isnan(H).sum(),np.nanmin(H),np.nanmax(H))
    np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','quellen','dgm1_4km.npz'),H=H,x0=497000,y0=5430000)
    def shade(h,s=1.):
        gy,gx=np.gradient(h,s);l=np.array([-1,1,1.2]);l=l/np.linalg.norm(l);n=np.dstack([-gx,-gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2)[:,:,None];return np.clip((n@l)*255,0,255).astype('u1')
    A=Image.fromarray(shade(H[::4,::4],4)[::-1]);
    x0,y0,w=2250,1960,200
    B=H[y0:y0+w,x0:x0+w];I=Image.fromarray(shade(B)[::-1]).resize((1000,1000),3);D=ImageDraw.Draw(I)
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f=plt.figure(figsize=(10,10),dpi=100);ax=f.add_axes([0,0,1,1]);ax.imshow(np.asarray(I),cmap='gray',extent=[499250,499450,5431960,5432160]);c=ax.contour(np.arange(499250,499450)+.5,np.arange(5431960,5432160)+.5,B,levels=np.arange(300,460,2),colors='orange',linewidths=.6);ax.clabel(c,c.levels[::2],fontsize=7,colors='yellow')
    ax.set_xticks(range(499250,499451,20));ax.set_yticks(range(5431960,5432161,20));ax.grid(color='cyan',lw=.3);
    for x in range(499260,499451,20):ax.text(x,5431962,str(x)[3:],color='cyan',fontsize=8)
    for y in range(5431980,5432161,20):ax.text(499251,y,str(y)[4:],color='cyan',fontsize=8)
    f.savefig('dem_n.png');A.save('dem_w.png')
