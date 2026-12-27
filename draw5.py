from engine4 import *
from keys import wasd
import buildcard
import chrome7
chrome=chrome7.screen("h")
Q='带我走进老特拉福德球场'
ask='就一幅画？怎么走进去？'
times=[.32,.466,.585,.74,.922,1.115,1.23,1.38,1.59,1.737,1.82]
times2=[10.59,10.692,10.74,10.86,10.94,11.09,11.235,11.33,11.41,11.5,11.58]
white='#fafbfb';ink='#121314';mute='#767879';violet='#6141b9'
w,h=3840,2160
S=w/784
def px(v):return int(round(S*v))
def frame():
    global im,d
    im=Image.new('RGB',(w,h),white);d=ImageDraw.Draw(im)
def bbox(x,y,r,b):return (px(x),px(y),px(r),px(b))
def rec(x,y,r,b,rad,fill,ol=None,stroke=.72):
    d.rounded_rectangle(bbox(x,y,r,b),radius=px(rad),fill=fill,outline=ol,width=max(1,px(stroke)))
def dot(x,y,r,fill=ink,ol=None,stroke=1.):
    d.ellipse(bbox(x-r,y-r,x+r,y+r),fill=fill,outline=ol,width=max(1,px(stroke)))
def line(pts,width=1.,fill=ink):
    d.line([(px(x),px(y)) for x,y in pts],fill=fill,width=max(1,px(width)),joint='curve')
def txt(x,y,s,size,fill=ink,anchor='lm',bold=False,eng=False):
    ff=('segoeuib.ttf' if bold else 'segoeui.ttf') if eng else ('msyhbd.ttc' if bold else 'msyh.ttc')
    d.text((px(x),px(y-size*.031)),s,fill,font=font(px(size),ff),anchor=anchor)
def curveLogo():
    out=[]
    for anchors in [[(-25,23),(-46,23),(-47,0),(-29,-4)],[(-29,-4),(-24,-33),(7,-33),(20,-10)],[(20,-10),(47,-14),(49,23),(25,23)]]:
        A=np.array(anchors)
        for t in np.linspace(0.,1.,42):
            out.append(np.array([(1-t)**3,3*(1-t)**2*t,3*t**2*(1-t),t**3])@A)
    return out+[out[0]]
anchors=curveLogo()
def logo(x,y,width):
    a=width/87
    line([(x+a*i,y+a*j) for i,j in anchors],6.1*a)
    line([(x+a*i,y+a*j) for i,j in [(-17,0),(-8,7.5),(-17,15)]],5.8*a)
    line([(x-3*a,y+15*a),(x+11*a,y+15*a)],5.8*a)
    for i,j in [(-17,0),(-17,15),(-3,15),(11,15)]:dot(x+i*a,y+j*a,2.74*a)
def tick(x,y,z,color):
    line([(x-6*z,y),(x-2*z,y+4*z),(x+7*z,y-5*z)],1.48*z,color)
def plus(x,y,r):
    line([(x-r,y),(x+r,y)],r*.177);line([(x,y-r),(x,y+r)],r*.177)
def elevated(x,y,a,b,r,n=1.):
    for i in range(8,0,-1):
        f=round(250-15*(1-i/8)**2*n)
        rec(x-i*.82*n,y-i*.49*n,a+i*.82*n,b+i*.96*n,r+i*.75*n,(f,f+1,f+1))
    rec(x,y,a,b,r,'#ffffff','#daddde',.8*n)
def pointer(x,y,z=1.,click=False):
    a=z*(.85 if click else 1.)
    path=[(x+a*i,y+a*j) for i,j in [(0,0),(1.75,19),(6.2,14),(10,22),(14,19.7),(10,12.6),(17,12.25)]]
    line(path+[path[0]],1.45*a,'#ffffff')
    d.polygon([(px(i),px(j)) for i,j in path],fill='#12141c')
def interp(t,*items):
    if t<=items[0][0]:return items[0][1]
    for (a,x),(b,y) in zip(items,items[1:]):
        if t<b:return x+(y-x)*fade(a,b,t)
    return items[-1][1]
def prompt(cx,cy,width,st,on=True,advanced=True,pressed=False):
    z=width/660;left=cx-width*.5;right=cx+width*.5
    elevated(left,cy,right,cy+113*z,22*z,.9*z)
    txt(left+22*z,cy+31*z,st if st else '和 Codex 一起工作',21*z,ink if st else '#919598')
    if on:
        x=left+(24+21*len(st))*z
        line([(x,cy+19*z),(x,cy+43*z)],1.05*z,'#377ed5')
    by=cy+84*z;b=right-31*z
    plus(left+29*z,by,8.5*z)
    txt(left+55*z,by,'帮我批准',14.1*z,'#484b4c')
    if advanced:
        txt(right-166*z,by,'GPT-6.3 Astra',14.6*z,ink,'rm',True,True)
        txt(right-134*z,by,'Ultra',14.5*z,violet,'mm',True,True)
    else:
        txt(right-166*z,by,'GPT-6.2 Astra',14.8*z,ink,'rm',True,True)
        txt(right-134*z,by,'中',14*z,'#555759','mm')
    line([(right-105*z,by-1.6*z),(right-101*z,by+2*z),(right-97*z,by-1.6*z)],1.*z)
    x=right-75*z
    rec(x-3.2*z,by-8*z,x+3.2*z,by+2*z,3.1*z,None,ink,1.38*z)
    d.arc(bbox(x-6*z,by-7*z,x+6*z,by+5*z),0,180,ink,width=max(1,px(1.36*z)))
    line([(x,by+5*z),(x,by+9*z)],1.4*z)
    dot(b,by,(15 if pressed else 17.55)*z,('#454548' if pressed else ink) if st else '#c4c6c6')
    line([(b,by+7.6*z),(b,by-7*z)],1.63*z,'white')
    line([(b-6.3*z,by-.35*z),(b,by-7*z),(b+6.3*z,by-.35*z)],1.59*z,'white')
    return b,by
@lru_cache(1)
def gradient():
    k=np.arange(2050)/2049
    colors=[[76,204,251],[94,166,254],[99,92,235],[153,93,243],[216,129,246]]
    arr=np.array([np.interp(k,np.linspace(0.,1.,5),a) for a in np.array(colors).T]).T.astype('u1')
    im=Image.fromarray(np.tile(arr[None,:,:],(184,1,1)))
    g=ImageDraw.Draw(im,'RGBA');rng=np.random.default_rng(792)
    for x,y,r,opacity in rng.uniform(0,1,(164,4)):
        x=x*2050;y=y*184;r=r*6+1
        g.ellipse((x-r,y-r,x+r,y+r),(255,255,255,int(16+opacity*92)))
    return im
def model(t):
    global d,im
    appear=fade(2.52,2.74,t)*(1.-fade(4.58,4.82,t))
    collapse=fade(3.53,3.88,t)
    selected=t>=3.42
    z=appear*(.99+.117*collapse+.05*fade(2.61,3.45,t))+.31*(1-appear)
    cx=392+179*(1-appear);cy=210+12*collapse+72*(1-appear)
    s=1.-collapse
    im=Image.blend(im,Image.new('RGB',im.size,white),.859*appear)
    d=ImageDraw.Draw(im)
    def X(v):return cx+v*z
    def Y(v):return cy+(v-60*s)*z
    elevated(X(-227),Y(-128),X(227),Y(128+120*s),27*z,1.5*z)
    if s>.7:rec(X(-216),Y(-114),X(216),Y(-61),12*z,'#eff0f2')
    if collapse>.075:
        logo(X(-186),Y(-87),34*z*collapse)
    txt(X(-198+41*collapse),Y(-87),'GPT-6.3 Astra',26*z,ink,'lm',False,True)
    if selected:
        tick(X(191),Y(-87),1.6*z,violet)
        if t<3.63:
            r=fade(3.42,3.63,t)
            dot(X(-13),Y(-79),z*(10+9*r),None,(round(171+68*r),round(147+94*r),round(230+12*r)),max(.36,z*3.1*(1-r)))

    if s>.54:
        for i,word in enumerate(['GPT-6.2 Astra','GPT-6.1 Sol']):
            shade=int(20+230*(1-fade(.54,.88,s)))
            txt(X(-198),Y(-87+(i+1)*60*s),word,26*z,(shade,shade,shade),'lm',False,True)
        if not selected:tick(X(191),Y(-27),1.57*z,ink)
    def B(v):return Y(v+120*s)
    line([(X(-202),B(-46)),(X(202),B(-46))],1.*z,'#dedfe1')
    v=fade(3.85,4.32,t)
    txt(X(-202),B(-14),'思考强度',22*z,'#4f5253')
    txt(X(202),B(-14),'Ultra   1.5 倍用量' if v>.73 else ('额度消耗  高' if v>.27 else '额度消耗  中'),21*z,violet if v>.25 else '#6a6c6c','rm')
    l,top,r,b=bbox(X(-202),B(21),X(202),B(57))
    mask=Image.new('L',(r-l,b-top))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,r-l-1,b-top-1),radius=(b-top)//2,fill=255)
    im.paste(gradient().resize((r-l,b-top),Image.Resampling.BILINEAR),(l,top),mask)
    vX=X(-62+231*v)
    dot(vX,B(39),16*z,'#ffffff')
    for j,x in enumerate([-186,-62,61,170]):
        hi=(j==round(1+2*v))
        if hi and j==3:rec(X(133),B(69),X(208),B(108),14*z,'#f1eafa')
        txt(X(x),B(89),['低','中','高','极高'][j],22*z,violet if hi and j==3 else (ink if hi else '#696c6e'),'mm',hi)
    mx=interp(t,(2.52,539),(3.09,X(4)),(3.42,X(-13)),(3.85,X(-65)),(4.32,X(151)),(4.59,X(173)),(4.82,674))
    my=interp(t,(2.52,294),(3.07,79),(3.42,Y(-80)),(3.85,B(37)),(4.32,B(38)),(4.59,B(43)),(4.82,285))
    return mx,my
def home(t):
    global d,im
    frame()
    width=interp(t,(0,413),(.095,413),(.42,570),(1.03,689),(2.31,730),(2.53,730),(3.22,1130),(4.5,1130),(4.99,657))
    z=width/660
    cx=interp(t,(0,462),(.095,462),(.74,392),(2.49,392),(3.12,148),(4.47,148),(5.,392))
    yy=interp(t,(0,226),(1.1,214),(2.29,201),(2.52,201),(3.22,221),(4.47,221),(5.02,208))
    if t<1.03:
        sc=width/413.
        xOffset=px(cx-sc*462)
        yOffset=px(yy-sc*226)
        if xOffset+sc*686.>0 or yOffset+sc*87.>0:
            im=chrome.transform((w,h),Image.Transform.AFFINE,(1/sc,0,-xOffset/sc,0,1/sc,-yOffset/sc),Image.Resampling.BILINEAR,fillcolor=white)
            d=ImageDraw.Draw(im)
    logo(cx,yy-105*z,49*z)
    txt(cx,yy-57*z,'我们要构建什么？',30.6*z,ink,'mm',True)
    n=sum(t>=i for i in times)
    x,y=prompt(cx,yy,width,Q[:n],t<2.6 and (n>0 or t>.1),t>3.43,5.26<=t<5.37)
    mx=interp(t,(0,472),(.43,175),(1.12,240),(1.95,500),(2.26,593),(2.52,528),(4.52,564),(4.89,670),(5.23,x-4))
    my=interp(t,(0,308),(.43,248),(1.1,319),(1.97,315),(2.45,292),(4.58,292),(5.26,y-6))
    if 2.52<t<4.82:mx,my=model(t)
    pointer(mx,my,1.+.41*fade(2.53,2.85,t)*(1.-fade(4.56,4.82,t)),any(a<=t<a+.098 for a in [2.55,3.42,4.3,5.26]))
    if t>5.41:im=Image.blend(im,Image.new('RGB',im.size,white),fade(5.41,5.68,t))
    return np.array(im)




