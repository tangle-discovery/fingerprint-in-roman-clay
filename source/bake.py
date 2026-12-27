"""Cuts the two faces out of the museum's own photographs, lines the back up with the front,
and lays the lit close-up of the dent over the back. No pixel is painted: only cut, turned, scaled, warped to fit, feathered."""
import numpy as np, json, os
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import least_squares, minimize
from scipy.interpolate import RBFInterpolator
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(here,'baked'); os.makedirs(out,exist_ok=True)
sheet=Image.open(here+'/raw/LIN32774B-six-sides.jpg').convert('RGB'); S=np.asarray(sheet)
PXMM=46.5                                   # sheet pixels per millimetre: one block of the photographed scale is 465 px
W,H=2800,1860; FO=(1600,3700); BO=(1560,420) # crop corners of front and back
def mask(o):
    a=S[o[1]:o[1]+H,o[0]:o[0]+W].min(2)[::4,::4]<238
    a=nd.binary_fill_holes(nd.binary_opening(a,iterations=2)); L,n=nd.label(a)
    return L==1+np.argmax(nd.sum(a,L,range(1,n+1)))
F,B=mask(FO),mask(BO); Bm=B[::-1]           # the back, turned over top to bottom
h,w=F.shape; g=np.mgrid[0:h,0:w].reshape(2,-1); c=np.array([w/2,h/2])
def back_from_front(p,xy):                   # front quarter-pixels -> mirrored back quarter-pixels
    t,dx,dy,s=p; r=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])/s
    return (xy-c-np.array([dx,dy]))@r.T+c
def lose(q):
    p=[q[0]*.1,q[1]*20,q[2]*20,1+q[3]*.05]; xy=back_from_front(p,g[::-1].T[::5].astype(float))
    v=nd.map_coordinates(Bm.astype(float),[xy[:,1],xy[:,0]],order=1); f=F.ravel()[::5]
    return -np.minimum(v,f).sum()/np.maximum(v,f).sum()
best=min((minimize(lose,[t,0,y,0],method='Nelder-Mead',options=dict(maxiter=220,initial_simplex=np.array([[t,0,y,0]]*5)+np.r_[np.zeros((1,4)),np.eye(4)*.3])) for t in(-.3,.3) for y in(-.5,.5)),key=lambda r:r.fun)
P=[best.x[0]*.1,best.x[1]*20,best.x[2]*20,1+best.x[3]*.05]
print('faces overlap %.3f, turn %.2f deg'%(-best.fun,np.degrees(P[0])))
def face_xy_to_sheet(xy,side):               # front crop pixels -> sheet pixels
    if side=='front': return xy+np.array(FO)
    q=back_from_front(P,xy/4)*4; q[:,1]=H-1-q[:,1]; return q+np.array(BO)
def clean(rgb,m):                            # carry the clay's own edge colour outwards so no white paper shows at the rim
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); return rgb[i[0],i[1]]
def sample(img,pts,shape):
    a=np.asarray(img).astype(np.float32); return np.stack([nd.map_coordinates(a[...,k],[pts[:,1],pts[:,0]],order=1,mode='nearest') for k in range(3)],-1).reshape(*shape,3)
TW,TH=1680,1116; k=W/TW
yy,xx=np.mgrid[0:TH,0:TW]; XY=np.c_[xx.ravel(),yy.ravel()]*k
soft=nd.gaussian_filter
# the front comes from the separate portrait of the panther, where the light shows its face; same fit, by outline
pan=Image.open(here+'/raw/LIN32774B-panther.jpg').convert('RGB'); pa=np.asarray(pan)[:2690,250:].min(2)[::4,::4]<238
L,n=nd.label(nd.binary_fill_holes(nd.binary_opening(pa,iterations=2))); pm=(L==1+np.argmax(nd.sum(pa,L,range(1,n+1)))).astype(float)
pc=np.array(nd.center_of_mass(pm))[::-1]; fc=np.array(nd.center_of_mass(F))[::-1]
def pfit(q,xy): t=q[0]*.1; r=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])*(1+q[3]*.05); return (xy-fc-np.array(q[1:3])*20)@r.T+pc
def plose(q): xy=pfit(q,g[::-1].T[::5].astype(float)); v=nd.map_coordinates(pm,[xy[:,1],xy[:,0]],order=1); f=F.ravel()[::5]; return -np.minimum(v,f).sum()/np.maximum(v,f).sum()
pb=minimize(plose,[0,0,0,0],method='Nelder-Mead',options=dict(maxiter=260,initial_simplex=np.r_[np.zeros((1,4)),np.eye(4)*.3])); print('panther portrait overlap %.3f'%-pb.fun)
fs=sample(pan,pfit(pb.x,XY/4)*4+np.array([250,0]),(TH,TW)); bs=sample(sheet,face_xy_to_sheet(XY,'back'),(TH,TW))
mf=nd.binary_erosion(fs.min(2)<232,iterations=5); mb=nd.binary_erosion(bs.min(2)<232,iterations=5)
def main(m): L,n=nd.label(m); return nd.binary_fill_holes(L==1+np.argmax(nd.sum(m,L,range(1,n+1))))
mf,mb=main(mf),main(mb)
Image.fromarray(clean(fs,mf).clip(0,255).astype('uint8')).save(out+'/front.jpg',quality=88)
Image.fromarray(clean(bs,mb).clip(0,255).astype('uint8')).save(out+'/back.jpg',quality=88)
# rim, shared by both faces, in millimetres from the middle, y down
both=mf&mb; cy,cx=np.array(nd.center_of_mass(both)); th=np.linspace(0,2*np.pi,240,endpoint=False); r=np.arange(0,1000,.5)
v=nd.map_coordinates(both.astype(float),[cy+np.outer(np.sin(th),r),cx+np.outer(np.cos(th),r)],order=1); R=soft((v>.5).sum(1)*.5,.6,mode='wrap')*k/PXMM
# the lit close-up: eight marks found by eye in both photographs (sheet px ; close-up px, turned half round)
M=np.array([[3817,1720,2953,2167],[3914,1867,3093,2355],[4030,1716,3297,2173],[4041,1418,3372,1737],[4068,1471,3405,1835],[3505,1605,2457,1965],[3530,1518,2522,1830],[3350,1158,2148,1325]],float)
a,b=M[:,:2],M[:,2:]; o=np.array([3700,1500.])
def Hm(p,x): u=(x-o)/500; q=1+u@p[6:8]; return np.c_[(p[0]+u@p[1:3])/q,(p[3]+u@p[4:6])/q]
p=least_squares(lambda p:(Hm(p,a)-b).ravel(),[2800,700,0,1900,0,700,0,0.],x_scale=[100]*6+[.1]*2).x
print('close-up marks, miss before bending (close-up px):',np.linalg.norm(Hm(p,a)-b,axis=1).round(1))
bend=RBFInterpolator(a/500,b-Hm(p,a),kernel='thin_plate_spline',smoothing=1e-3)
close=Image.open(here+'/raw/LIN32774B-fingerprint.jpg').convert('RGB').rotate(180)
# patch window in front-crop pixels, around the dent
dent=np.array([2035.,980.]); half=np.array([640.,640.]); N=1280
yy,xx=np.mgrid[0:N,0:N]; XY=dent-half+np.c_[xx.ravel(),yy.ravel()]*(2*half[0]/N)
sp=face_xy_to_sheet(XY,'back'); q=Hm(p,sp)+bend(sp/500)
Image.fromarray(sample(close,q,(N,N)).clip(0,255).astype('uint8')).save(out+'/dent.jpg',quality=88)
mm=lambda x,y:[round((x-cx*k)/PXMM,2),round((y-cy*k)/PXMM,2)]
json.dump(dict(rim=[round(float(x),2) for x in R],uv=dict(cx=cx/TW,cy=cy/TH,sx=PXMM/W,sy=PXMM/H),patch=dict(c=mm(*dent),half=round(half[0]/PXMM,3)),crop=dict(cx=cx*k,cy=cy*k,px=PXMM)),open(out+'/shape.json','w'))
print('length %.1f mm, height %.1f mm'%(R[np.r_[0,120]].sum(),R[np.r_[60,180]].sum()))
