"""Okeanos-style thumbnail: tinted satellite map, labels, arrow, portrait in red circle, big outlined text.
usage: thumb_okeanos.py spec.json out.jpg"""
import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
import numpy as np
P='/home/user/Bukky-1/engine/public/'; W,H=1280,720
sp=json.load(open(sys.argv[1]))
lon0,lon1,lat0,lat1=sp['box']
world=Image.open(P+'static/earth-blue-marble.jpg').convert('RGB')
x0=int((lon0+180)/360*world.width); x1=int((lon1+180)/360*world.width); y0=int((90-lat0)/180*world.height); y1=int((90-lat1)/180*world.height)
bg=world.crop((x0,y0,x1,y1)).resize((W,H))
a=np.asarray(bg).astype(float); g=a.mean(2,keepdims=True)
a=np.clip(0.5*a+0.5*np.concatenate([g*1.05+20,g*0.82+10,g*0.6],2),0,255)
bg=ImageEnhance.Brightness(ImageEnhance.Contrast(Image.fromarray(a.astype('uint8'))).enhance(1.2)).enhance(sp.get("bright",0.8))
base=bg.convert('RGBA'); d=ImageDraw.Draw(base)
def px(lon,lat): return ((lon-lon0)/(lon1-lon0)*W, (lat0-lat)/(lat0-lat1)*H)
for t,lon,lat,s in sp.get('labels',[]):
    f=ImageFont.truetype(P+'fonts/PTSerif-Bold.ttf',s); x,y=px(lon,lat)
    for dx,dy in ((2,2),(-2,2),(2,-2),(-2,-2)): d.text((x+dx,y+dy),t,font=f,fill=(0,0,0))
    d.text((x,y),t,font=f,fill=(250,240,220))
if sp.get('arrow'):
    (l1,a1),(l2,a2)=sp['arrow']; p1=px(l1,a1); p2=px(l2,a2); d.line([p1,p2],fill=(225,30,30,255),width=10)
    import math; ang=math.atan2(p2[1]-p1[1],p2[0]-p1[0]); L=34
    d.polygon([p2,(p2[0]-L*math.cos(ang-0.45),p2[1]-L*math.sin(ang-0.45)),(p2[0]-L*math.cos(ang+0.45),p2[1]-L*math.sin(ang+0.45))],fill=(225,30,30,255))
glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((790,10,1290,510),fill=(200,0,0,190)); base=Image.alpha_composite(base,glow.filter(ImageFilter.GaussianBlur(35)))
circ=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(circ).ellipse((820,40,1250,470),fill=(165,10,15,255)); base=Image.alpha_composite(base,circ)
port=ImageOps.autocontrast(Image.open(sp['portrait']).convert('RGB' if sp.get('color') else 'L'),cutoff=1)
pw,ph=400,560; port=ImageOps.fit(port,(pw,ph),centering=(0.5,sp.get('cy',0.2))).convert('RGB')
mask=Image.new('L',(pw,ph),0); md=ImageDraw.Draw(mask); md.ellipse((5,0,pw-5,pw-10),fill=255); md.rectangle((5,(pw-10)//2,pw-5,ph),fill=255)
m=np.asarray(mask).astype(float)/255*np.clip((ph-np.arange(ph)[:,None])/90,0,1)
base.paste(port,(835,60),Image.fromarray((m*255).astype('uint8')))
d=ImageDraw.Draw(base)
for t,y,s in sp['text']:
    F=ImageFont.truetype(P+'fonts/PTSerif-Bold.ttf',s)
    for dx in range(-7,8,2):
        for dy in range(-7,8,2): d.text((36+dx,y+dy),t,font=F,fill=(140,8,12))
    d.text((36,y),t,font=F,fill=(255,255,255))
base.convert('RGB').save(sys.argv[2],quality=92)
