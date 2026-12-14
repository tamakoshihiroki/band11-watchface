"""試作用の天体・季節別の枝・翻訳ラベルをLVGLのパレットに描画する。"""
import subprocess,io
from math import sin,cos,pi,hypot,sqrt,exp
from random import Random
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[2]

def save(path,im):
    tile=im.convert('RGBA').quantize(colors=256).convert('RGBA')
    colors={}
    pixels=bytes(colors.setdefault(p,len(colors)) for p in tile.getdata())
    palette=b''.join(bytes((b,g,r,a)) for r,g,b,a in colors)
    path.write_bytes(struct.pack('<I',10|(im.width<<10)|(im.height<<21))+palette.ljust(1024,b'\0')+pixels)

def orb(n):
    w=56
    a=(n or 0)*pi/15
    rng=Random(570)
    im=Image.new('RGBA',(w,w))
    for y in range(w):
        for x in range(w):
            u,v=(x+.5-w/2),(y+.5-w/2)
            r=hypot(u,v)
            if r<23:
                z=sqrt(23**2-r*r)
                f=max(0,min(1,(u*sin(a)-z*cos(a))*1.6+.5))
                texture=0.9+.05*sin(.7*u+cos(v))+.04*sin(.4*v-u*.3)+rng.uniform(-.08,.08)
                light=(.83+.17*z/23)*texture
                rgb=tuple(min(255,round((dark+(bright-dark)*f)*light)) for dark,bright in zip((35,56,91),(292,270,216)))
                im.putpixel((x,y),(*rgb,min(255,int((23-r)*340))))
            else:
                im.putpixel((x,y),(248,216,156,int((1-cos(a))*36*exp(-(r-23)/2))))
    return im

def solar(path):
    # 白く露出した中心から青空側へ連続的に減衰する光。輪郭線なし。
    size=96
    palette=bytearray()
    for i in range(256):
        palette.extend((round(255-32*exp(-((i-176)/64)**2)),251,255,i))
    pixels=bytearray()
    for y in range(size):
        for x in range(size):
            u,v=x+.5-48,y+.5-48
            r=hypot(u,v)
            halo=108*exp(-(r/24)**2)+104*exp(-(r/11)**2)
            core=165/(1+exp((r-6)*.85))
            pixels.append(min(255,round(core+halo)))
    path.write_bytes(struct.pack('<I',10|(size<<10)|(size<<21))+palette+pixels)

def monthly(folder):
    # 1月は雪山を画面幅いっぱいに表示し、ほかの月は左右どちらか一方を使う。
    source=ROOT/'assets/faceb/months/winter.png'
    args=['magick',str(source),'-crop','1448x356+0+730','+repage',
          '-resize','212x58','-gravity','center','-background','none','-extent','212x58',
          '-channel','A','-fx','a*max(0,min(1,(min(j,h-1-j)-3)/13))','+channel','png32:-']
    save(folder/'leaf1.bin',Image.open(io.BytesIO(subprocess.check_output(args))))
    for atlas,months,rows in [
        ('a',[4,7,11],[0,311,622,955]),
        ('b',[2,3,5,6],[0,302,626,948,1254]),
        ('c',[8,9,10,12],[0,302,616,943,1254])]:
        source=ROOT/'assets/faceb/months'/(atlas+'.png')
        for month,y,end in zip(months,rows,rows[1:]):
            right=month in (2,5,7,9,12)
            offset=627 if right else 0
            fade='a*max(0,min(1,(min(j,h-1-j)-3)/10))'
            cmd=['magick',str(source),'-crop',f'627x{end-y}+{offset}+{y}','+repage',
                 '-resize','114x58','-gravity','center','-background','none','-extent','114x58',
                 '-channel','A','-fx',fade,'+channel','-gravity','northwest','-extent',
                 f'212x58-{98 if right else 0}+0','png32:-']
            tile=Image.open(io.BytesIO(subprocess.check_output(cmd)))
            path=folder/f'leaf{month}.bin'
            save(path,tile)

def generate(folder):
    for i in range(30): save(folder/f'luna{i}.bin',orb(i))
    solar(folder/'sol.bin')
    monthly(folder)
    code=''
    for i,(lang,file,walk,brisk) in enumerate([
        ('ja','season/noto.ttf','散歩日和です','少し早歩きしよう'),
        ('en','outfit/Outfit.ttf','Nice day to walk','Try a brisk walk'),
        ('zh-Hans','season/sc.ttf','适合散步','快走一会儿'),
        ('zh-Hant','season/tc.ttf','適合散步','快走一會兒')]):
        font=ImageFont.truetype(str(ROOT/'assets/type'/file),80)
        if hasattr(font,'get_variation_axes'):
            font.set_variation_by_axes([600])
        for name,label in [('walk',walk),('brisk',brisk)]:
            width=min(164,round(font.getlength(label)/4)+2)
            im=Image.new('RGBA',(width*4,116))
            ImageDraw.Draw(im).text((width*2,55),label,font=font,anchor='mm',fill='#a2ffda')
            save(folder/f'{name}{i}.bin',im.resize((width,29),Image.Resampling.LANCZOS))
            code+=f'language_widths["{lang}"].{name}={width}\nlanguage_assets["{lang}"].{name}="{name}{i}"\n'
    return code

def stars():
    rng=Random(1127)
    im=Image.new('RGB',(212,520))
    for y in range(520):
        for x in range(212):
            dist=y-178+.58*x+8*sin(x/38)
            haze=exp(-dist**2/1600)*(.6+.2*sin(x*.13+sin(y*.2))+.2*rng.random())
            v=haze*58+15*exp(-((y-390)/140)**2)+rng.random()*3
            im.putpixel((x,y),(int(2+.12*v),int(10+.53*v),int(32+v)))
    for i in range(630):
        x,y=rng.randrange(212),rng.randrange(520)
        if i<260: y=round(178-.58*x+rng.gauss(0,24))
        if not 0<=y<520 or hypot(x-106,y-29)<26: continue
        r=4 if i%26==0 else 1
        for u in range(max(x-r,0),min(x+r+1,212)):
            for v in range(max(y-r,0),min(y+r+1,520)):
                d=hypot(u-x,v-y)
                p=(255 if r==4 else rng.randint(60,219))*exp(-d*(1.06 if r==4 else 3.7))
                im.putpixel((u,v),tuple(min(255,round(c+p*t)) for c,t in zip(im.getpixel((u,v)),(.78,.91,1.25))))
    return im
