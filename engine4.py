from pathlib import Path
import sys,os,math,subprocess,time,json
D=Path(__file__).resolve().parent;root=D;out=root;u=root/'plates';assets=out/'Media';temp=root/'render-preview';temp.mkdir(exist_ok=True)
sys.path.insert(0,str(root/'cache/flow'))
import numpy as np,moderngl as gl,cv2 as cv
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from math import pi,sin,cos
from functools import lru_cache
cv.setNumThreads(4)
def fade(a,b,t):
    q=min(1,max(0,(t-a)/(b-a)))
    return q*q*(3.-2*q)
@lru_cache(None)
def font(px,f='msyh.ttc'):
    return ImageFont.truetype('C:/Windows/Fonts/'+f,px)
@lru_cache(None)
def label(message,letter,hit,scale):
    S=scale
    size=round(50*S)
    f=font(size,'msyhbd.ttc')
    w=round(210*S+f.getlength(message));h=round(136*S)
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=(18,19,20,186),outline=(255,255,255,65),width=2)
    a=round(24*S);b=h-a
    d.rounded_rectangle((a,a,b,b),round(18*S),fill='#ef3349' if hit else '#fafafa')
    d.text((h/2,h*.477),letter,fill='#ffffff' if hit else '#191919',anchor='mm',font=font(round(53*S),'segoeuib.ttf'))
    d.text((h+8*S,h*.477),message,fill='white',anchor='lm',font=f)
    return im
def put(pic,im,x,y,alpha=1.):
    if alpha<=0:return
    a=np.asarray(im);w,h=im.size
    x=int(x-w/2);y=int(y-h/2)
    dest=pic[y:y+h,x:x+w];mask=(a[:,:,3:4].astype('float32')*(alpha/255))
    dest[:]=(dest*(1-mask)+a[:,:,:3]*mask+.499).astype(np.uint8)
def writer(ff,k,name,w,h):
    target=assets/(name+'-'+k+'.mp4')
    cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',str(w)+'x'+str(h),'-framerate','60','-i','pipe:0','-an','-vf','scale=iw:ih:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','h264_nvenc','-profile:v','high','-level:v','5.2','-preset','p5','-tune','hq','-rc','vbr','-cq','14','-b:v','0','-maxrate','158M','-bufsize','192M','-g','60','-bf','3','-spatial-aq','1','-aq-strength','6','-movflags','+faststart',str(temp/target.name)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=0)
    def send(x=None):
        if x is None:
            proc.stdin.close();assert not proc.wait()
            os.replace(temp/target.name,target)
        else:
            data=memoryview(x).cast('B')
            while data:
                sent=proc.stdin.write(data)
                assert sent>0
                data=data[sent:]
    return send
def texture(c,img,levels=2):
    tx=c.texture((img.shape[1],img.shape[0]),img.shape[2],img.tobytes(),alignment=1)
    tx.repeat_x=tx.repeat_y=False
    if levels:tx.build_mipmaps(max_level=levels);tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    else:tx.filter=(gl.LINEAR,gl.LINEAR)
    return tx
def quad(c,fs):
    prg=c.program(vertex_shader="""#version 330
out vec2 q; void main(){
q=vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
gl_Position=vec4(2.*q-1.,0.,1.);
}""",fragment_shader='#version 330\nin vec2 q;out vec4 frag;\n'+fs)
    return prg,c.vertex_array(prg,[])
grade="""
uniform float t;
vec3 finish(vec3 col){
    return col*(1.+.0005*sin(t*2.75));
}
"""
def projection(mm,ratio):
    n,f=.07,460.
    return np.array([[mm/18*max(1.,1./ratio),0,0,0],[0,-mm/18*max(1.,ratio),0,0],[0,0,-(f+n)/(f-n),-2*n*f/(f-n)],[0,0,-1.,0]])
def mat(p,n,m):p[n].write(np.ascontiguousarray(m.T,'f4').tobytes())
def loadcv(path):
    for i in range(600):
        if path.exists():break
        time.sleep(.5)
    im=cv.imread(str(path))
    assert im is not None,path
    return cv.cvtColor(im,cv.COLOR_BGR2RGB)
def size(k):
    return (2160,3840) if k=='v' else (3840,2160)
def small(a,path,scale=.25):
    cv.imwrite(str(temp/(path+'.jpg')),cv.resize(a,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,94])


