from captionfix import *
s=int(ROWS[51][2]);x,y,a,bl=layer(51,False);h,w=a.shape
src=Path('build/cloud_out/pulled_fun')/(ROWS[51][1]+'.mp4');v=capture(V);index=json.loads((folder/'字幕补片51.json').read_text('utf8'));dd=capture(src)
data=[]
for j in [30,31,32]:
 v.set(1,s+j);dd.set(1,j);g,im=v.read();k,raw=dd.read();assert g and k
 fp=folder/'51'/f'{j}_0.png';before=cv.imdecode(np.fromfile(fp,'u1'),1);reg=before.copy();don=full(raw)[y:y+h,x:x+w].astype('f');base=im[y:y+h,x:x+w].astype('f');yy,xx=np.indices(a.shape);ax=xx+x;ay=yy+y
 # 捂嘴的手经过前两个字时，以保留原动作的旧底片作参照。
 ww=((a<.01)&(ax>610)&(ax<875)).astype('f');field=cv.GaussianBlur((base-don)*ww[:,:,None],(0,0),12)/(cv.GaussianBlur(ww,(0,0),12)[:,:,None]+.001)
 adjusted=np.clip(don+np.clip(field,-13,13),0,255)
 if j==31:
  region=np.clip((ax-608)/25,0,1)*np.clip((897-ax)/36,0,1)
  ink=cv.GaussianBlur(cv.dilate((a>.009).astype('f'),np.ones((13,13),'u1')),(0,0),1.6)
  mix=(region*ink)[:,:,None];reg[:]=np.uint8(np.clip(np.rint(reg*(1-mix)+adjusted*mix),0,255));fp.write_bytes(cv.imencode('.png',reg,[16,2])[1].tobytes())
 z0=im.copy();z1=im.copy();z0[y:y+h,x:x+w]=before;z1[y:y+h,x:x+w]=reg
 data.append(np.hstack([z[952:1040,600:900] for z in [im,z0,z1]]))
storeimg(folder/'手指接回.jpg',np.vstack(data))
