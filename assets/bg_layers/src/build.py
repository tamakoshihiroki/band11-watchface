#!/usr/bin/env python3
"""Rebuild generated artwork into reusable layers. Requires Pillow and numpy."""
from pathlib import Path
import json, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
W,H=424,1040
WEATHERS=['clear','partly','overcast','rain','thunder','snow','fog']
TIMES=['day','dusk','night']
STACK={t:[f'sky_{t}']+({'day':['sun'],'night':['moon'],'dusk':[]}[t])+['{weather}']+([] if t=='day' else [f'tint_{t}']) for t in TIMES}
Y,X=np.mgrid[:H,:W]/2

def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def source(n): return np.asarray(Image.open(ROOT/'raw'/f'{n}.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255

def rgba(rgb,a):
 return Image.fromarray(np.uint8(np.clip(np.dstack([rgb,a]),0,1)*255+.5),'RGBA')
def composite(folder,weather,time,body=True):
 names=[n for n in STACK[time] if body or n not in ('sun','moon')]
 names=[('wx_'+weather if weather!='clear' else None) if n=='{weather}' else n for n in names]
 out=None
 for n in filter(None,names):
  im=Image.open(ROOT/folder/f'{n}.png').convert('RGBA')
  out=im if out is None else Image.alpha_composite(out,im)
 return out

def quantize(im,n):
 from scipy.cluster.vq import kmeans2
 from scipy.spatial import cKDTree
 rng=np.random.default_rng(731)
 if im.getextrema()[3]==(255,255):
  rgb=im.convert('RGB')
  pal=rgb.quantize(n,method=Image.Quantize.MEDIANCUT)
  q=rgb.quantize(palette=pal,dither=Image.Dither.FLOYDSTEINBERG)
  q.info['transparency']=bytes([255]*n)
  return q
 a=np.asarray(im,dtype=float).reshape(-1,4)/255
 if np.all(a==a[0]):
  q=Image.new('P',im.size);q.putpalette(list(np.uint8(a[0,:3]*255))+[0]*765)
  q.info['transparency']=bytes([round(a[0,3]*255)])
  return q
 # Separate fully opaque pixels so palette averaging cannot leak the celestial body.
 opaque=a[:,3]>=1;partial=(a[:,3]>0)&~opaque
 groups=[opaque,partial];palette=[np.zeros(4)];indices=np.zeros(len(a),dtype=np.uint8)
 budgets=[max(8,n//3),n-1-max(8,n//3)] if opaque.any() else [0,n-1]
 for mask,budget in zip(groups,budgets):
  if not mask.any():continue
  values=a[mask];features=np.column_stack([values[:,:3]*values[:,3:],values[:,3]*.75])
  sample=features[rng.choice(len(features),min(14000,len(features)),replace=False)]
  unique=np.unique(sample,axis=0);k=min(budget,len(unique))
  if k==1:centers=unique[:1]
  else:centers,_=kmeans2(sample,k,iter=18,minit='++',seed=731)
  ca=np.clip(centers[:,3:]/.75,0,1)
  if mask is opaque:ca[:]=1
  colors=np.clip(centers[:,:3]/np.maximum(ca,.001),0,1)
  entries=np.column_stack([colors,ca]);entries=np.round(entries*255)/255
  mapped=np.column_stack([entries[:,:3]*entries[:,3:],entries[:,3]*.75])
  noise=rng.uniform(-.0018,.0018,features.shape);noise[:,3]=0
  ix=cKDTree(mapped).query(features+noise)[1]
  indices[mask]=ix+len(palette);palette.extend(entries)
 q=Image.fromarray(indices.reshape(im.height,im.width),'P')
 pal=np.uint8(np.array(palette)*255)
 q.putpalette(pal[:,:3].ravel().tolist()+[0]*(768-3*len(pal)))
 q.info['transparency']=bytes(pal[:,3])
 return q

def compact_palette(data, q):
 """Losslessly remove unused palette entries; retain 8-bit indexed PNG + tRNS."""
 import struct,zlib
 count=q.getextrema()[1]+1
 out=bytearray(data[:8]);pos=8
 while pos<len(data):
  length=struct.unpack('>I',data[pos:pos+4])[0]
  kind=data[pos+4:pos+8];payload=data[pos+8:pos+8+length]
  if kind==b'PLTE':payload=payload[:count*3]
  if kind==b'tRNS':payload=payload[:count]
  out.extend(struct.pack('>I',len(payload))+kind+payload+struct.pack('>I',zlib.crc32(kind+payload)&0xffffffff))
  pos+=length+12
 return bytes(out)

def error(a,b):
 a=np.asarray(a.convert('RGBA'),float)/255;b=np.asarray(b.convert('RGBA'),float)/255
 # Measure actual display error over dark and medium-blue backdrops.
 e=[]
 for bg in [np.array([.03,.06,.13]),np.array([.12,.3,.55])]:
  aa=a[:,:,:3]*a[:,:,3:]+bg*(1-a[:,:,3:]);bb=b[:,:,:3]*b[:,:,3:]+bg*(1-b[:,:,3:])
  e.append((aa-bb)*255)
 v=np.stack(e);return float(np.sqrt(np.mean(v*v))),float(np.percentile(np.abs(v),99))

def weather_calm(weather, effects=True):
 """Extract soft mottling and 3–4 rounded lobes from generated artwork."""
 from scipy.ndimage import gaussian_filter, gaussian_filter1d
 raw=source('cloud_mottle_v4')
 v=gaussian_filter(raw@np.array([.2126,.7152,.0722]),8)
 # Last substantial matte crossing extracts the generated lower outline.
 contour=[]
 for x in range(W):
  ys=np.flatnonzero(v[:,x]>.12)
  contour.append(ys[-1]/2 if len(ys) else 140)
 contour=gaussian_filter1d(np.array(contour),12 if weather!='fog' else 22)
 wave=(contour-contour.min())/max(float(np.ptp(contour)),1)
 edge=137+40*wave[None,:]
 half=25 if weather!='fog' else 30
 a=1-smooth(edge-half,edge+half,Y)
 # Guarantee the body box locally, with a smooth outward transition. This
 # does not impose a full-width horizontal cutoff.
 dx=np.maximum(np.maximum(119-X,X-201),0)
 distance=np.hypot(dx,np.maximum(Y-132,0))
 guard=1-smooth(0,42,distance)
 a=np.maximum(a,guard)
 a=np.maximum(a,.045*np.clip(v/.5,0,1)*(1-smooth(210,275,Y)))
 a*=1-smooth(265,300,Y)
 # Large-scale source mottling, expressed as +/-9% LINEAR luminance.
 texture=v-gaussian_filter(v,65)
 if weather=='fog':texture=gaussian_filter(texture,18)
 norm=max(float(np.percentile(np.abs(texture[:240]),98)),.001)
 texture=np.clip(texture/norm,-1,1)
 srgb=np.array([.37,.44,.51])*(.88 if weather=='thunder' else 1)
 linear=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
 colored=linear[None,None,:]*(1+(.07 if weather=='fog' else .09)*texture[:,:,None])
 color=np.where(colored<=.0031308,colored*12.92,1.055*colored**(1/2.4)-.055)
 if weather=='fog':
  mist=gaussian_filter(source('fog_veil_v3').mean(2),(17,52))
  lower=smooth(195,250,Y)
  bands=np.clip(mist*1.15,0,.19)*(1-smooth(485,515,Y))
  a=np.maximum(a,bands*lower)
  mix=smooth(195,265,Y)[:,:,None]
  color=color*(1-mix)+np.array([.54,.61,.68])*mix
 a[a<.004]=0
 base=rgba(color,a)
 if not effects or weather not in ['rain','snow','thunder']:return base
 name={'rain':'rain_detail_v2','snow':'snow_detail_v2','thunder':'lightning_detail_v2'}[weather]
 rgb=source(name);detail=rgb.max(2)
 if weather=='thunder':
  da=np.clip((detail-.003)*1.6,0,1)**.67
  da*=1-smooth(151,161,Y)
  light=[.88,.93,1.0]
 else:
  da=np.clip((detail-.007)*(2.25 if weather=='rain' else 2.0),0,1)**.7
  da*=1-smooth(300,340,Y)
  # Softly reduce concentration behind the two text lines, without a visible box.
  text=smooth(35,65,X)*(1-smooth(150,175,X))*smooth(145,175,Y)*(1-smooth(245,270,Y))
  da*=1-.62*text
  light=[.82,.9,.98] if weather=='rain' else [.91,.95,1.0]
 da[da<.004]=0
 return Image.alpha_composite(base,rgba(np.broadcast_to(light,(H,W,3)),da))

def main():
 for d in ['canvas','device','preview']: (ROOT/d).mkdir(exist_ok=True)
 layers={};stats={}
 for t in TIMES:
  n='sky_'+t;rgb=source(n)
  if t=='day':rgb*=.83  # retain generated gradient, improve central white-text contrast
  layers[n]=rgba(rgb,np.ones((H,W)))
 for n in ['sun','moon']:
  rgb=source(n);v=rgb.max(2);a=np.clip((v-.008)/.992,0,1)**.8
  # Smoothly limit glow to the occlusion box, no sharp clipped edges.
  support=smooth(121,134,X)*(1-smooth(187,199,X))*smooth(1,12,Y)*(1-smooth(109,128,Y))
  a*=support;a[a<.004]=0
  color=np.divide(rgb,np.maximum(v[:,:,None],.001)**.8)
  layers[n]=rgba(color,a)
 # Preserve the original partly-cloudy algorithm exactly.
 n='wx_partly';rgb=source(n);v=rgb@np.array([.2126,.7152,.0722])
 a=np.clip((v-.012)/.82,0,1)**.9
 r=np.sqrt(((X-163)/32)**2+((Y-67)/36)**2)
 a*=.12+.88*smooth(.7,1.5,r);a*=1-smooth(245,300,Y);a[a<.005]=0
 layers[n]=rgba((.65+.35*v)[:,:,None]*np.array([.45,.52,.59]),a)
 for w in ['overcast','rain','thunder','snow','fog']:
  layers['wx_'+w]=weather_calm(w)
 for n,c,a in [('tint_dusk',[.46,.22,.18],.20),('tint_night',[.025,.055,.14],.50)]:
  layers[n]=rgba(np.broadcast_to(c,(H,W,3)),np.full((H,W),a))
 for n,im in layers.items():
  im.save(ROOT/'canvas'/f'{n}.png',optimize=True)
  small=im.resize((212,520),Image.Resampling.LANCZOS)
  candidates=[]
  for count in ([2] if n.startswith('tint') else [32,64,128,256]):
   q=quantize(small,count);rmse,p99=error(small,q)
   buf=io.BytesIO();q.save(buf,format='PNG',optimize=True,bits=8)
   data=buf.getvalue()
   if n in ['wx_overcast','wx_rain','wx_thunder','wx_snow','wx_fog']:
    data=compact_palette(data,q)
   candidates.append((count,q,data,rmse,p99))
  # Select smallest encoded candidate meeting conservative image error bounds.
  # Fine rain tolerates <2.1% RGB error in its sparse brightest detail;
  # use the smaller palette while retaining the same global RMSE bound.
  detail_limit=5.3 if n=='wx_rain' else 4
  valid=[c for c in candidates if c[3]<=1.3 and c[4]<=detail_limit]
  if n=='wx_fog':valid=[c for c in valid if c[0]>=64]
  selected=min(valid,key=lambda c:len(c[2])) if valid else candidates[-1]
  count,q,data,rmse,p99=selected
  (ROOT/'device'/f'{n}.png').write_bytes(data)
  stats[n]={'colors':count,'bytes':len(data),'rmse_255':round(rmse,3),'p99_error_255':round(p99,3),'candidates':[{'colors':c[0],'bytes':len(c[2]),'rmse':round(c[3],3),'p99':round(c[4],3)} for c in candidates]}
 (ROOT/'src/quantization.json').write_text(json.dumps(stats,indent=2))
 (ROOT/'src/stack.json').write_text(json.dumps(STACK,indent=2))
 font='/System/Library/Fonts/HelveticaNeue.ttc'
 ftemp=ImageFont.truetype(font,60);ftime=ImageFont.truetype(font,92);label=ImageFont.truetype(font,23)
 mask=Image.new('L',(W,H));ImageDraw.Draw(mask).rounded_rectangle((0,0,W-1,H-1),radius=W//2,fill=255)
 sheet=Image.new('RGB',(3*248,7*568),(19,25,36));draw=ImageDraw.Draw(sheet)
 for row,w in enumerate(WEATHERS):
  for col,t in enumerate(TIMES):
   # Preview actual quantized device output at 2x, then render text at canvas resolution.
   im=composite('device',w,t).resize((W,H),Image.Resampling.NEAREST)
   d=ImageDraw.Draw(im);d.text((W/2,360),'18°',font=ftemp,anchor='mm',fill='white');d.text((W/2,449),'10:09',font=ftime,anchor='mm',fill='white')
   im.putalpha(mask);im.save(ROOT/'preview'/f'{w}_{t}.png',optimize=True)
   thumb=im.resize((212,520),Image.Resampling.LANCZOS)
   sheet.paste(thumb,(col*248+18,row*568+33),thumb)
   draw.text((col*248+124,row*568+15),f'{w} / {t}',font=ImageFont.truetype(font,20),anchor='mm',fill=(215,225,240))
 sheet.save(ROOT/'preview/contact_sheet.png',optimize=True)
 print('Built 13 layers × 2 resolutions; 21 previews + contact sheet.')

if __name__=='__main__':main()
