"""月齢別の試作。月の海の大まかな位置を固定し、欠け際の向きと光量だけを変える。"""
import numpy as np
from PIL import Image

def moon(n, warm=False):
    size=56
    m=4*size
    y,x=(np.indices((m,m))+.5-m/2)/4
    r=np.hypot(x,y)
    tilt=np.deg2rad(23)
    u=(x*np.cos(tilt)-y*np.sin(tilt))/22
    v=(x*np.sin(tilt)+y*np.cos(tilt))/22
    z=np.sqrt(np.maximum(0,1-u*u-v*v))
    rng=np.random.default_rng(37)
    def noise(k):
        return np.array(Image.fromarray(rng.standard_normal((k,k)).astype('float32')).resize((m,m),Image.Resampling.BICUBIC))
    grain=noise(45)
    ridge=noise(19)
    # 雨の海・嵐の大洋・晴れの海・静かの海・危難の海などの近似輪郭
    sea=np.zeros_like(r)
    for a,b,w,h in [
        (-.24,-.48,.34,.28),(-.66,-.27,.25,.43),(-.57,.05,.25,.23),
        (-.25,-.08,.21,.115),(-.65,.37,.14,.15),(.26,-.39,.2,.19),
        (.47,-.15,.24,.17),(.70,.05,.15,.17),(.53,.22,.11,.12),
        (.82,-.31,.12,.12),(-.09,-.79,.45,.058)]:
        sea=np.maximum(sea,1-((u-a)/w)**2-((v-b)/h)**2)
    sea=np.clip(.32+sea*1.8+ridge*.22+grain*.17,0,1)
    reflect=1-(.23 if warm else .33)*sea+.044*ridge+.06*grain+.038*noise(90)
    for a,b in [(-.15,.68),(-.33,-.17)]:
        dist=np.hypot(u-a,v-b)
        reflect+=np.exp(-dist*4)*(.18+.08*np.cos(23*np.arctan2(v-b,u-a)))
    angle=n*np.pi/15
    light=u*np.sin(angle)-z*np.cos(angle)
    sun=np.clip(light+.023*grain*abs(np.sin(angle)),0,1)
    glow=np.clip(sun*12,0,1)**.55
    lit=(.69+.34*sun**.48+.2*max(0,np.cos(angle)))*reflect
    light_color=np.array([255,238,192] if warm else [255,252,237])
    dark=np.array([9,17,35])*reflect[:,:,None]
    rgb=dark+(lit[:,:,None]*light_color-dark)*glow[:,:,None]
    edge=np.clip(u*np.sin(angle)*1.4-np.cos(angle),0,1)
    alpha=(48*np.exp(-np.abs(r-22)/2.7)+19*np.exp(-np.abs(r-22)/6))*edge*np.clip((28-r)/3,0,1)
    rgb[r>=22]=light_color
    rgba=np.dstack((rgb,np.where(r<22,255,alpha)))
    return Image.fromarray(np.uint8(np.clip(rgba,0,255))).resize((size,size),Image.Resampling.LANCZOS)
