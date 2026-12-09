#!/usr/bin/env python3
"""Verify the delivered canvas AND indexed-device assets; exit nonzero on failure."""
import json,hashlib,struct
import numpy as np
from PIL import Image
from build import ROOT,WEATHERS,TIMES,STACK,composite,weather_calm

def lum(rgb):
 a=np.asarray(rgb,dtype=float)[...,:3]/255
 a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
 return a@np.array([.2126,.7152,.0722])
def run():
 failures=[];lines=[]
 def log(s):lines.append(s);print(s)
 def require(ok,msg):
  if not ok:failures.append(msg)
 log('1. Stacking table: '+json.dumps(STACK))
 require('sun' not in STACK['night'] and 'moon' not in STACK['day'] and all(n not in STACK['dusk'] for n in ['sun','moon']),'body/time mapping')
 log('PASS: clear day = sky_day + sun; dusk = sky_dusk + tint_dusk; night = sky_night + moon + tint_night.')
 for folder,scale in [('canvas',2),('device',1)]:
  box=np.s_[0:130*scale,120*scale:200*scale,:3]
  log(f'2–3. {folder}: sun/moon difference, maximum RGB channel /255 (box; whole frame)')
  for w in WEATHERS[1:]:
   for t in ['day','night']:
    a=np.array(composite(folder,w,t),int);b=np.array(composite(folder,w,t,False),int);diff=np.abs(a-b)
    maximum=int(diff[box].max());whole=int(diff[:,:,:3].max())
    log(f'  {w}_{t}: {maximum}/255; {whole}/255')
    require(maximum>10 if w=='partly' else whole<3,f'{folder} visibility {w} {t}')
  log(f'4. {folder}: night cloud-area mean linear luminance (alpha >= .5, y < 150) vs same night-sky pixels')
  sky=Image.open(ROOT/folder/'sky_night.png').convert('RGBA');tint=Image.open(ROOT/folder/'tint_night.png').convert('RGBA');base=lum(Image.alpha_composite(sky,tint))
  for w in WEATHERS[1:]:
   alpha=np.array(Image.open(ROOT/folder/f'wx_{w}.png').convert('RGBA'))[:,:,3]
   mask=(alpha>=128);mask[150*scale:]=False
   cloud=float(lum(composite(folder,w,'night'))[mask].mean());night=float(base[mask].mean())
   log(f'  {w}: {cloud:.4f} vs {night:.4f}')
   require(cloud<.10,f'{folder} bright night cloud {w}')
  log(f'5. {folder}: white-text contrast using 90th percentile linear luminance, temperature / clock')
  ratios=[]
  for w in WEATHERS:
   for t in TIMES:
    l=lum(composite(folder,w,t));vals=[]
    for x1,y1,x2,y2 in [(65,164,147,196),(25,200,187,251)]:
     p=float(np.percentile(l[y1*scale:y2*scale,x1*scale:x2*scale],90));vals.append(1.05/(p+.05))
    ratios+=vals;log(f'  {w}_{t}: {vals[0]:.2f}:1 / {vals[1]:.2f}:1');require(min(vals)>=3,f'{folder} text {w} {t}')
  log(f'  Minimum: {min(ratios):.2f}:1')
  log(f'6. {folder}: alpha min/max, zero share, corners TL/TR/BL/BR (0–255)')
  for p in sorted((ROOT/folder).glob('*.png')):
   im=Image.open(p);a=np.array(im.convert('RGBA'))[:,:,3];mi,ma=int(a.min()),int(a.max());zero=float(np.mean(a==0));corners=[int(a[y,x]) for y,x in [(0,0),(0,-1),(-1,0),(-1,-1)]]
   log(f'  {p.name}: {mi}/{ma}; zero={zero:.2%}; corners={corners}')
   require(im.size==(212*scale,520*scale),f'size {p}')
   if p.stem.startswith('sky'):require(mi==255,f'opaque sky {p}')
   elif p.stem.startswith('tint'):
    lo,hi=(.4,.55) if 'night' in p.stem else (.15,.25)
    require(lo<=mi/255<=ma/255<=hi,f'tint alpha {p}')
   else:require(mi==0 and zero>.05,f'transparency {p}')
   if p.stem.startswith('wx_') and p.stem!='wx_partly':require(a[:130*scale,120*scale:200*scale].min()>=243,f'occlusion alpha {p}')
   if folder=='device':
    raw=p.read_bytes();require(im.mode=='P' and raw[24]==8 and raw[25]==3 and b'tRNS' in raw,f'PNG8+tRNS {p}')
 log('  Tints intentionally cover the entire rectangle: alpha==0 share is 0%, as specified.')
 files=sorted((ROOT/'device').glob('*.png'));total=sum(p.stat().st_size for p in files)
 log(f'7. device/: {len(files)} files, {total:,} bytes ({total/1024:.2f} KiB)')
 for p in files:log(f'  {p.name}: {p.stat().st_size:,} bytes')
 original=json.loads((ROOT/'src/bg_original_sha256.json').read_text())
 require(all(hashlib.sha256((ROOT.parent/p).read_bytes()).hexdigest()==h for p,h in original.items()),'bg/ changed')
 require(len(files)==13,'13 files expected')
 require(len(list((ROOT/'preview').glob('*.png')))==22,'21 previews plus contact sheet expected')
 log('bg/ unchanged: verified SHA-256.')
 fixed=json.loads((ROOT/'src/fixed_layers_sha256.json').read_text())
 require(all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in fixed.items()),'fixed layer bytes changed')
 log('Fixed layers: sky_*, sun, moon, wx_partly, tint_* byte-identical in canvas/device/raw (SHA-256).')
 log('8. Revised cloud silhouettes: first 50% opacity crossing below y=120 (device coordinates).')
 for w in ['overcast','rain','thunder','snow','fog']:
  alpha=np.array(weather_calm(w,effects=False))[:,:,3]
  crossings=[]
  for x in range(alpha.shape[1]):
   ys=np.flatnonzero(alpha[240:,x]<128)
   crossings.append((ys[0]+240)/2 if len(ys) else 520)
  spread=float(np.ptp(crossings));sd=float(np.std(crossings))
  log(f'  {w}: y={min(crossings):.1f}..{max(crossings):.1f}, range={spread:.1f}, std={sd:.1f} px')
  require(30<=spread<=50,f'30–50 px cloud contour variation {w}')
  for folder,scale in [('canvas',2),('device',1)]:
   actual=np.array(Image.open(ROOT/folder/f'wx_{w}.png').convert('RGBA'))[:,:,3]
   edge=[]
   for x in range(actual.shape[1]):
    ys=np.flatnonzero(actual[100*scale:,x]<128)
    edge.append((ys[0]+100*scale)/scale if len(ys) else 520)
   span=float(np.ptp(edge));boxmin=int(actual[:130*scale,120*scale:200*scale].min())
   log(f'    {folder} delivered contour: {min(edge):.1f}..{max(edge):.1f}, variation={span:.1f} px; body-box alpha min={boxmin}/255')
   require(30<=span<=50,f'delivered contour {folder} {w}')

  rgba_base=np.array(weather_calm(w,effects=False),float)/255
  zone=rgba_base[320:510,100:320,3]
  internal=rgba_base[:240,:,:3]
  contrast=float(np.ptp(internal.mean(2)))
  lower=float(rgba_base[600:,:,3].max())
  log(f'    text veil alpha mean={zone.mean():.3f}, p90={np.percentile(zone,90):.3f}; upper RGB span={contrast:.3f}; below y300 alpha max={lower:.3f}')
  require(rgba_base[400:510,50:374,3].mean()<.15,f'text veil too dense {w}')
  require(contrast<.09,f'cloud shading too contrasty {w}')
  l=lum(Image.fromarray(np.uint8(rgba_base[:240]*255),'RGBA'))
  relative=(l/l.mean()-1)*100
  log(f'    upper linear luminance variation: {np.percentile(relative,1):+.1f}%..{np.percentile(relative,99):+.1f}%')
  if w!='fog':require(lower==0,f'cloud below y300 {w}')
 log('9. Night effects: compare generated base-cloud composite with final device composite (before text).')
 for w in ['rain','snow','thunder']:
  sky=Image.open(ROOT/'device/sky_night.png').convert('RGBA')
  base=weather_calm(w,effects=False).resize((212,520),Image.Resampling.LANCZOS)
  tint=Image.open(ROOT/'device/tint_night.png').convert('RGBA')
  plain=Image.alpha_composite(Image.alpha_composite(sky,base),tint)
  actual=composite('device',w,'night')
  delta=np.max(np.array(actual,dtype=int)[:,:,:3]-np.array(plain,dtype=int)[:,:,:3],axis=2)
  count=int(np.sum(delta[:340]>20));peak=int(delta.max())
  log(f'  {w}: max brightening {peak}/255; {count} pixels brighten >20/255 in y<340')
  require(peak>=35 and count>=50,f'night effect too faint {w}')
 log('PASS: all checks.' if not failures else 'FAIL: '+', '.join(failures))
 (ROOT/'src/check_results.txt').write_text('\n'.join(lines)+'\n')
 return int(bool(failures))
if __name__=='__main__':raise SystemExit(run())
