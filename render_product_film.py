"""Software-render a 10 second, 24 fps cinematic fragrance product film.
Run: .render-venv/bin/python render_product_film.py
"""
import math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

W,H,FPS,FRAMES=1280,720,24,240
OUT=os.path.join(os.path.dirname(__file__),'product_reveal.mp4')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(size,bold=False):
    p=FONT_BOLD if bold else FONT
    try:return ImageFont.truetype(p,size)
    except:return ImageFont.load_default()
def lerp(a,b,t):return a+(b-a)*t
def glow(canvas,xy,r,color,alpha=100):
    layer=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.ellipse((xy[0]-r,xy[1]-r,xy[0]+r,xy[1]+r),fill=(*color,alpha))
    layer=layer.filter(ImageFilter.GaussianBlur(r*.62));canvas.alpha_composite(layer)
def centered(draw,xy,text,f,fill,anchor='mm'):
    draw.text(xy,text,font=f,fill=fill,anchor=anchor)
def frame(i):
    t=i/(FRAMES-1)
    im=Image.new('RGBA',(W,H),(7,12,22,255))
    # Deep blue-black studio backdrop with a warm halo behind the hero.
    pix=im.load()
    for y in range(H):
        v=y/H
        c=(int(7+4*v),int(13+5*v),int(24+11*v),255)
        for x in range(W): pix[x,y]=c
    glow(im,(W//2,300),360,(35,62,88),118)
    glow(im,(910,300),220,(157,91,37),43)
    d=ImageDraw.Draw(im,'RGBA')
    # Subtle architectural lines in the studio.
    for x in (125,1160):
        d.line((x,130,x,465),fill=(114,155,190,22),width=2)
    d.line((0,486,W,486),fill=(147,171,193,28),width=1)
    # Ground shadow, softened.
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.ellipse((365,470,920,574),fill=(0,0,0,195)); sh=sh.filter(ImageFilter.GaussianBlur(34)); im.alpha_composite(sh)
    d=ImageDraw.Draw(im,'RGBA')
    # Round display plinth, perspective ellipse and bevelled metallic rim.
    cx=640+int(10*math.sin(t*math.pi*2)); py=505
    d.ellipse((337,438,943,569),fill=(22,29,39,255),outline=(180,133,76,235),width=3)
    d.ellipse((347,445,933,557),fill=(29,37,48,255),outline=(89,103,118,230),width=2)
    d.ellipse((374,449,906,540),fill=(13,20,30,255),outline=(153,111,60,220),width=2)
    # Turntable grooves
    for off,col in ((10,(102,118,133,95)),(15,(185,133,70,70))):
        d.arc((337+off,438+off//3,943-off,569-off//3),5,175,fill=col,width=2)
    # Bottle does a slow, subtle reveal turn: shift, skew, and changing side face width.
    ang=math.sin(t*math.pi*2)*0.14
    cx += int(math.sin(t*math.pi*2)*9)
    top=176; bottom=470; bw=276; skew=int(ang*75); side=int(26+abs(math.sin(t*math.pi*2))*22)
    left=cx-bw//2; right=cx+bw//2
    # Bottle silhouette with luminous edge and dark glass side face.
    front=[(left+16,top+22),(left+40,top),(right-40,top),(right-15,top+22),(right-6,bottom-15),(right-25,bottom),(left+25,bottom),(left+6,bottom-15)]
    sidepoly=[(right-15,top+22),(right+side,top+8),(right+side+3,bottom-13),(right-25,bottom)]
    d.polygon(sidepoly,fill=(8,15,23,255),outline=(149,169,182,190))
    d.polygon(front,fill=(11,18,27,255),outline=(179,193,200,250))
    # Glass edge reflections, broad softboxes and vertical bevel glints.
    d.line((left+24,top+32,left+15,bottom-24),fill=(208,221,220,190),width=4)
    d.line((right-22,top+34,right-27,bottom-25),fill=(134,178,196,175),width=3)
    d.line((left+43,top+12,right-43,top+12),fill=(245,222,171,120),width=2)
    # Gradient glass sheen
    d.polygon([(left+35,top+24),(left+65,top+20),(left+54,bottom-28),(left+27,bottom-25)],fill=(87,127,151,48))
    d.polygon([(right-68,top+23),(right-57,top+22),(right-54,bottom-24),(right-64,bottom-23)],fill=(128,173,190,38))
    # Metallic collar and neck.
    d.rounded_rectangle((cx-72,top-17,cx+72,top+28),radius=8,fill=(166,111,49,255),outline=(242,204,137,255),width=2)
    d.rectangle((cx-58,top-13,cx+58,top-6),fill=(237,198,129,220))
    # Stopper, gold anodized cylinder with curved highlights.
    cap_top=top-95
    d.rounded_rectangle((cx-69,cap_top+5,cx+69,top-17),radius=13,fill=(153,100,43,255),outline=(237,195,120,255),width=2)
    d.rectangle((cx-54,cap_top+17,cx-45,top-28),fill=(241,211,160,155))
    d.line((cx+46,cap_top+19,cx+50,top-27),fill=(80,54,31,200),width=4)
    d.rounded_rectangle((cx-59,cap_top,cx+59,cap_top+16),radius=7,fill=(204,157,92,255),outline=(248,218,164,220),width=2)
    # Label plaque with subtle paper grain and clean typography.
    lx1,lx2=cx-91,cx+91; ly1,ly2=286,414
    d.rounded_rectangle((lx1,ly1,lx2,ly2),radius=3,fill=(218,202,169,255),outline=(248,231,193,255),width=2)
    d.line((lx1+8,ly1+8,lx2-8,ly1+8),fill=(255,246,218,125),width=1)
    centered(d,(cx,321),'A U R E L',font(25,True),(26,31,33,255))
    d.line((cx-43,343,cx+43,343),fill=(99,73,44,210),width=1)
    centered(d,(cx,365),'EAU  DE  PARFUM',font(11),(53,48,41,255))
    centered(d,(cx,394),'NO. 08  ·  75 ML',font(9),(95,78,57,235))
    # Tiny specular glint travels across the shoulder, timed to the camera move.
    gx=int(lerp(left+38,right-40,t)); d.line((gx,top+36,gx+22,top+95),fill=(223,236,238,45),width=2)
    # Floating dust: tiny warm/cool points, gently drifting.
    for j in range(45):
        phase=j*2.399
        xx=640+math.cos(phase)* (210+35*math.sin(j*1.2))+18*math.sin(t*2*math.pi+j)
        yy=330+math.sin(phase)*(135+25*math.cos(j*1.5))+20*math.sin(t*2*math.pi+j*.7)
        rr=1+(j%3==0)
        d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(242,195,126,60+(j%4)*25))
    # Cinematic title card, restrained editorial typography.
    fade=min(1,t*5,(1-t)*5)
    centered(d,(640,72),'A U R E L',font(15),(229,196,143,int(220*fade)))
    centered(d,(640,104),'THE ART OF STILLNESS',font(10),(213,221,228,int(150*fade)))
    # Thin lower frame line and chapter marker.
    d.line((510,627,770,627),fill=(205,164,103,int(110*fade)),width=1)
    centered(d,(640,650),'EAU DE PARFUM     ·     PARIS',font(10),(198,207,216,int(155*fade)))
    # Gentle vignette: translucent radial darkening, strongest at frame edges.
    vign=Image.new('RGBA',(W,H),(0,0,0,0)); vd=ImageDraw.Draw(vign)
    for k in range(18):
        pad=k*15; alpha=int(5+k*0.44)
        vd.rectangle((pad,pad,W-pad,H-pad),outline=(0,0,0,alpha),width=15)
    vign=vign.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(vign)
    return im.convert('RGB')

ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
cmd=[ffmpeg,'-y','-f','rawvideo','-vcodec','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb24','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',OUT]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
try:
    for n in range(FRAMES):
        proc.stdin.write(frame(n).tobytes())
        if n%24==0: print(f'Rendered {n}/{FRAMES} frames',flush=True)
    proc.stdin.close()
    err=proc.stderr.read().decode(errors='replace')
    code=proc.wait()
    if code: raise RuntimeError(err[-4000:])
finally:
    if proc.poll() is None: proc.kill()
print('Wrote',OUT)
