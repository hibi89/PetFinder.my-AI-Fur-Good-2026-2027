"""Offline paired ridge ranker for the Same Spot studio. No network or data downloads."""
import json
from pathlib import Path
import numpy as np

N = 40
SPLITS = [('Fit', 401, 900), ('Tune', 908, 180), ('Test', 1203, 360)]
K = 6
yy, xx = np.mgrid[:N, :N]
X = (xx + .5) / N
Y = (yy + .5) / N
central = np.exp(-((X-.5)**2 + (Y-.42)**2) / .082)
left = np.exp(-((X-.35)**2 + (Y-.40)**2) / .018)
right = np.fliplr(left)
lower = np.exp(-((X-.50)**2 + (Y-.58)**2) / .025)
whole = np.ones_like(X)
masks = [m / m.sum() for m in (whole,central,left,right,lower)]

def draw(seed, groups):
    """Each synthetic identity shares head shape and markings across seven independent views."""
    r = np.random.default_rng(seed)
    n = K + 1
    def identity(a,b):
        return r.uniform(a,b,(groups,1,1,1))
    def view(a,b):
        return r.uniform(a,b,(groups,n,1,1))
    cat = identity(0,1) < .5
    fur = identity(68,228)
    face_w = identity(.243,.34)
    gap = identity(.081,.145)
    muzzle = np.where(cat,identity(.086,.115),identity(.123,.191))
    # Affine camera and crude left/right yaw. No view is guaranteed to be optimal.
    roll = view(-.39,.39)
    yaw = view(-.9,.9)
    tx,ty = view(.35,.65),view(.275,.52)
    scale = view(.76,1.25)
    for z,lo,hi in [(roll,-.09,.09),(yaw,-.25,.25),(tx,.455,.545),(ty,.345,.444),(scale,.92,1.10)]:
        z[:,0] = r.uniform(lo,hi,(groups,1,1))
    co,si = np.cos(roll), np.sin(roll)
    x = ((X-tx)*co+(Y-ty)*si)/scale
    y = (-(X-tx)*si+(Y-ty)*co)/scale
    def ellipse(u,v,a,b):
        return ((x-u)/a)**2+((y-v)/b)**2 < 1
    bg = view(33,225) + view(-68,69)*X + view(-88,95)*Y
    bg += np.where(X > view(.1,.9), view(-65,65), 0)
    pix = np.where(ellipse(0,.56,.33,.37),fur*.92,bg)
    for s in (-1,1):
        ear = ellipse(s*face_w*.86,np.where(cat,-.15,.038),.094,np.where(cat,.148,.215))
        pix = np.where(ear,fur*.58,pix)
    head = ellipse(0,.041,face_w,.285)
    patch = ellipse(identity(-.23,.23),identity(-.18,.04),identity(.06,.14),identity(.07,.17))
    pix = np.where(head,fur*(1-.26*patch)+view(-48,48)*x,pix)
    eye_x = gap*(1-.29*np.abs(yaw))
    drift = yaw*.101
    for s in (-1,1):
        u = drift+eye_x*s
        pix = np.where(ellipse(u,0,.048,.046),fur*.54,pix)
        pix = np.where(ellipse(u,0,.031,.028),18,pix)
        pix = np.where(ellipse(u-.009,-.008,.009,.008),240,pix)
    nose = .166*yaw
    length = muzzle*view(.89,1.21)
    pix = np.where(ellipse(nose,length+.016,.103,.08),fur*1.20,pix)
    pix = np.where(ellipse(nose,length,.044,.028),24,pix)
    pix = np.where(ellipse(nose,length+.051,.058,.009),40,pix)
    occ = view(0,1)<.23
    occ[:,0] = False
    line = view(.36,.67)
    pix = np.where(occ & (Y>line),view(15,240),pix)
    pix = pix*view(.78,1.16) + r.normal(size=pix.shape)*view(1,10)
    blur = view(0,1)
    for threshold in (.26,.60,.88):
        pad = np.pad(pix,((0,0),(0,0),(1,1),(1,1)),mode='edge')
        avg = sum(pad[...,i:i+N,j:j+N] for i in range(3) for j in range(3))/9
        pix = np.where(blur>threshold,avg,pix)
    images = np.clip(np.rint(pix),0,255).astype('uint8')
    # Hidden keypoints never enter the feature vector.
    distances = []
    for u,v in [(drift-eye_x,0),(drift+eye_x,0),(nose,length),(nose,length+.08),(-face_w,.045),(face_w,.045)]:
        a = tx + scale*(co*u-si*v)
        b = ty + scale*(si*u+co*v)
        sq = (a[:,1:]-a[:,:1])**2 + (b[:,1:]-b[:,:1])**2
        distances.append(np.sqrt(sq))
    penalty = occ[:,1:] * np.clip(.66-line[:,1:],0,.27)*.45 + .024*blur[:,1:]**2
    loss = (np.mean(distances,axis=0)+penalty)[...,0,0]
    return images,loss,cat[:,0,0,0],occ[:,1:,0,0]

def features(images):
    z=images.astype(float)
    def diff(z,axis):
        return np.roll(z,-1,axis=axis)-np.roll(z,1,axis=axis)
    gx,gy = diff(z,-1),diff(z,-2)
    for arr in [gx,gy]:
        arr[...,[0,-1],:]=0
        arr[...,:,[0,-1]]=0
    edge = np.hypot(gx,gy)
    out=[]
    for w in masks:
        def avg(t):
            return (w*t).sum(axis=(-1,-2))
        for t in [z,edge]:
            a=t-avg(t)[...,None,None]
            b=np.sqrt(avg(a*a)+4)
            out.append(avg(a[:,:1]*a[:,1:])/(b[:,:1]*b[:,1:]))
        mag=np.sqrt(avg(edge**2)+4)
        out.append(avg(gx[:,:1]*gx[:,1:]+gy[:,:1]*gy[:,1:])/(mag[:,:1]*mag[:,1:]))
        out.append(np.abs(np.log(mag[:,:1]/mag[:,1:])))
        out.append(np.log(mag[:,1:]))
    return np.stack(out,axis=-1)

def batch(seed,count):
    packs=[]
    for ix in range(0,count,30):
        frames,loss,cats,occ=draw(seed+ix,min(30,count-ix))
        packs.append((features(frames),loss,cats,occ,frames))
    return tuple(np.concatenate(parts,axis=0) for parts in zip(*packs))

def fit(data,alpha):
    x,y=data[:2]
    # Center every group, equivalent to least squares on all unordered pair differences.
    y=-y
    A=(x-x.mean(1,keepdims=True)).reshape(-1,x.shape[-1])
    b=(y-y.mean(1,keepdims=True)).ravel()
    return np.linalg.solve(A.T@A + alpha*np.eye(A.shape[1]),A.T@b)

def metric(scores,loss):
    choice=np.argsort(-scores,axis=1,kind='stable')
    best=loss.argmin(axis=1)
    regret=loss[np.arange(len(best)),choice[:,0]]-loss.min(axis=1)
    return [round(float((best==choice[:,0]).mean()*100),2),
            round(float((best[:,None]==choice[:,:3]).any(axis=1).mean()*100),2),
            round(float(100*regret.mean()),3)]

def evaluate():
    train,valid,test=[batch(seed,count) for _,seed,count in SPLITS]
    search={a:metric(valid[0]@fit(train,a),valid[1]) for a in (.01,1,10,50,100,200,500)}
    alpha=min(search,key=lambda a:search[a][-1])
    w=fit(train,alpha)
    x,y,cats,occ,imgs=test
    scores=x@w
    result={label:metric(values,y) for label,values in [
        ('Last in list',np.tile(np.arange(K),(len(x),1))),('Sharpness',x[:,:,4]),
        ('Whole-frame correlation',x[:,:,0]),('Center correlation',x[:,:,5]),('Pairwise ridge',scores)]}
    print('Validation',search)
    print('Model | top 1 (%) | top 3 (%) | excess loss × 100')
    for label,row in result.items():print(label,*row,sep=' | ')
    for label,use in [('Short muzzle',cats),('Long muzzle',~cats),('Any occlusion',occ.any(axis=1)),('Clear albums',~occ.any(axis=1))]:
        print(label,int(use.sum()),metric(scores[use],y[use]))
    hits=(scores.argmax(axis=1)==y.argmin(axis=1)).astype(float)
    samples=np.random.default_rng(10).choice(hits,(2000,len(hits))).mean(axis=1)
    interval=np.round(np.percentile(samples,[2.5,97.5])*100,1)
    print('Top-1 bootstrap interval',interval)
    data={'grid':N,'groups':len(y),'alpha':alpha,'weights':w.tolist(),'test':result,'interval':interval.tolist()}
    return data,test,scores

if __name__=='__main__':
    data,test,scores=evaluate()
    Path('model.js').write_text('window.SameSpotModel='+json.dumps(data,indent=2)+';\n',encoding='utf-8')

