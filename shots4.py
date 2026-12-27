from engine4 import *
from balance4 import pitchbalance
W,H=3840,2160
ctx=gl.create_standalone_context(require=330)
print('GPU',ctx.info['GL_RENDERER'],flush=True)
F=ctx.simple_framebuffer((W,H),components=4,samples=4)
from lens import Lens
optic=Lens(ctx);flat=optic.fb
from sward import micro,finish
pr,bgv=quad(ctx,grade+finish+"""
uniform mat3 pole;
uniform sampler2D image;
uniform int mode;
uniform float defocus;
uniform float light;
void main(){
    vec3 v=pole*vec3(q,1.);
    vec2 uv=v.xy/v.z;
    float lod=defocus;
    if(mode==1) {
        float mast=1.-smoothstep(.006,.011,abs(uv.x-(.38-.018*(uv.y-.4))));
        float nearPole=mast*smoothstep(.38,.405,uv.y);
        lod*=1.-nearPole;
    }
    if(mode==3){
        float rack=smoothstep(.48,1.92,t);
        float nearSeat=smoothstep(.638,.73,uv.y);
        lod+=mix(1.64*(1.-nearSeat),1.38*nearSeat,rack);
    }
    if(mode==2) lod*=.63+.37*smoothstep(.82,.5,uv.y);
    vec3 a=textureLod(image,uv,max(0.,lod)).rgb;
    if(lod>.42){
        vec2 dl=vec2(exp2(lod)/float(textureSize(image,0).x)*.48,0.);
        a=a*.35+.1625*(textureLod(image,uv+dl,lod).rgb+textureLod(image,uv-dl,lod).rgb+textureLod(image,uv+dl.yx,lod).rgb+textureLod(image,uv-dl.yx,lod).rgb);
    }
    float farY=mode==1?.366:(mode==2?.54:(mode==3?.29:.483));
    float h=mode==1?.81:(mode==2?.56:(mode==3?3.6:.9));
    float y=max(.04,uv.y-farY);
    vec2 ground=vec2(uv.x-.5,h*.51)*(h/y);
    float amt=mode==3?.13:(mode==4?.82:.94);
    a=sward(a,ground,amt*smoothstep(.046,.126,y)*(1.-smoothstep(.44,3.35,mode==1?defocus:lod)));
    float atmos=1.-smoothstep(farY-.08,farY+.14,uv.y);
    a=mix(a,vec3(.64,.69,.77),atmos*(1.-smoothstep(.45,.73,a.g))*.038);
    frag=vec4(finish(a)*light,1.);
}
""".replace('smoothstep(.82,.5,uv.y)','(1.-smoothstep(.50,.82,uv.y))'))
flag=ctx.program(vertex_shader="""#version 330
in vec3 xyz;
in vec2 st;
uniform float time;
uniform mat4 camera;
uniform mat4 source;
out vec2 uv;
out vec3 pt;
out vec2 cloth;
void main(){
    float u=st.x,v=st.y;
    vec3 pos=xyz;
    vec4 orig=source*vec4(xyz,1.);
    uv=.5+.5*orig.xy/orig.w;
    float gust=.86+.19*sin(2.53*time-.85*u)+.15*cos(4.11*time-1.7*u);
    float f1=7.82*u-1.44*v-5.43*time-.52*sin(time*2.9)-.41*cos(1.1*time);
    float f2=14.96*u+1.72*v-9.13*time-.86*sin(time*2.9)-.53*cos(3.09*time+.49*v);
    float delta=pow(u,1.65)*gust*(.030*sin(f1)+.0095*sin(f2)+.004*sin(20.1*u-2.7*v-14.1*time));
    pos+=vec3(.825,.566,.38)*delta;
    pos+=u*u*vec3(-.004,.002,-.009)*cos(4.31*time+v*1.37+.7*sin(time*2.64));
    pt=pos;cloth=st;
    gl_Position=camera*vec4(pos,1.);
}
""",fragment_shader="""#version 330
uniform sampler2D pattern;
in vec2 uv;
in vec3 pt;
in vec2 cloth;
out vec4 frag;
void main(){
    vec3 n=normalize(cross(dFdx(pt),dFdy(pt)));
    float v=dot(n,normalize(vec3(.25,-.54,1.)));
    vec3 rgb=texture(pattern,(uv-.36)/.28).rgb;
    float edge=min(min(cloth.x,1.-cloth.x),min(cloth.y,1.-cloth.y));
    float weave=sin(cloth.x*2006.+sin(cloth.y*164.))*.014+cos(cloth.y*1922.)*.013;
    float glint=.052*pow(max(0.,v),3.5);
    float stripe=abs(edge-.0145);
    float stitch=(1.-smoothstep(.00045,.0014,stripe))*smoothstep(-.6,-.44,sin((cloth.x+cloth.y)*654.));
    float scatter=.037+.154*dot(n,vec3(.15,-.56,.95));
    rgb=rgb*(1.114+weave+scatter)+vec3(1.,.58,.45)*(glint+stitch*.044);
    rgb=mix(vec3(dot(rgb,vec3(.24,.68,.08))),rgb,.908);frag=vec4(rgb,1.);
}
""")
net=ctx.program(vertex_shader="""#version 330
in vec3 xyz;
uniform float time;
uniform mat4 camera;
out vec3 point;
void main(){
    vec3 p=xyz;
    float x=max(0.,min(1.,(-p.x-52.5)/1.90)),z=max(0.,min(1.,(p.z-.049)/2.416)),y=max(0.,min(1.,(p.y+3.66)/7.32));
    float ripple=sin(1.98*time+1.9*p.y+.23*sin(2.0*p.z-2.7*time))+.26*sin(5.6*time+4.*p.z-2.4*p.y);
    p.x+=.0135*sin(3.14159*z)*x*sin(3.14159*y)*ripple;
    p.z+=.0065*z*sin(3.14159*y)*sin(3.14159*x)*ripple;
    p.y+=.008*sin(3.14159*z)*sin(3.14159*x)*ripple;
    point=p;
    gl_Position=camera*vec4(p,1.);
}
""",fragment_shader="""#version 330
in vec3 point;
out vec4 frag;
uniform vec3 eye;
void main(){
    vec3 n=normalize(cross(dFdx(point),dFdy(point)));
    vec3 view=normalize(eye-point);
    vec3 L=normalize(vec3(.51,-.82,1.));
    float lambert=dot(n,L);
    float frontal=abs(dot(n,view));
    float z=clamp(point.z/2.5,0.,1.);
    float s=.592+.13*lambert+.047*frontal+z*.061+.117*max(0.,lambert);
    float strand=.013*sin(dot(point,vec3(820.1,784.,649.2)));
    s+=strand;
    vec3 shade=s*vec3(1.018,1.0,.954);
    frag=vec4(shade,1.);
}
""")
ab=np.load(u/'cloth.npz')
flocal=ab['cam']
gcam=np.load(u/'goalkeeper.npy')
ffocal=20.6;gfocal=16.65
vertices=np.hstack([ab['xyz'],np.stack(np.meshgrid(np.linspace(0,1,101),np.linspace(0,1,61)),2).reshape(-1,2)]).astype('f4')
tri=np.arange(6161).reshape(61,101)[:-1,:-1].ravel()[:,None]+np.array([0,1,102,0,102,101])
fvao=ctx.vertex_array(flag,[(ctx.buffer(vertices.tobytes()),'3f 2f','xyz','st')],index_buffer=ctx.buffer(tri.astype('i4').tobytes()))
mesh=np.memmap(u/'mesh.f32',mode='r',dtype='f4').reshape(-1,3,3)
idx=0
for line in (u/'geometry.tsv').read_text(encoding='utf8').splitlines():
    n,ob,group=line.split('\t')
    if ob=='West | Knotted net':
        points=mesh[idx:idx+int(n)]
        break
    idx+=int(n)
nvao=ctx.vertex_array(net,[(ctx.buffer(points.tobytes()),'3f','xyz')])
def glyph():
    im=Image.new('RGBA',(1880,434));d=ImageDraw.Draw(im)
    def spaced(y,word,f,spacing,col):
        width=sum(f.getlength(s) for s in word)+spacing*(len(word)-1)
        x=940-width*.5
        for s in word:
            d.text((round(x),y),s,font=f,anchor='lm',fill=col)
            x+=f.getlength(s)+spacing
    d.rounded_rectangle((889,56,991,63),3,'#e93440')
    spaced(195,'老特拉福德',font(158,'STZHONGS.TTF'),28,'#fffcf6')
    spaced(348,'OLD TRAFFORD',font(49,'segoeuib.ttf'),21,'#f8f6ef')
    sh=Image.new('RGBA',im.size);sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)))
    return Image.alpha_composite(sh,im)
title=glyph()
def path(name,b,t):
    s=fade(0,1,b)
    if name=='flag':
        return (.536-.093*s,.55-.062*s,.786-.094*b,.0019*sin(1.34*t),1.41+1.88*fade(.0,1.03,t)-.43*fade(2.48,3.5,t))
    if name=='goal':
        return (.458+.077*s,.548-.079*s,.774-.002*s,-.0015*cos(1.6*t),2.21-1.28*fade(1.1,3.4,t))
    if name=='stand':
        return (.521-.050*s,.637-.193*fade(0, .94,b),.699+.075*s,.0023*sin(1.81*t),.19)
    return (.474+.026*fade(.0,.78,b),.527-.018*s,.796+.104*s,.00078*sin(2.1*t)*(1.-s),.04)
def project(n,f,s,t,cam,name):
    x,y,z,roll,bl=path(name,s,t)
    global axis
    if name!='final':
        x+=.00073*sin(4.46*t)+.00033*cos(1.9*t+.79)
        y+=.00064*cos(3.82*t)+.00028*cos(7.1*t)
        z*=1.+.0019*bl
    fw=f/z
    rotX=math.atan((y-.5)*36./f);rotY=math.atan((x-.5)*36./f)
    cast=np.array([[cos(rotY),0,-sin(rotY)],[0,1,0],[sin(rotY),0,cos(rotY)]])@np.array([[1,0,0],[0,cos(rotX),sin(rotX)],[0,-sin(rotX),cos(rotX)]])@np.array([[cos(roll),-sin(roll),0],[sin(roll),cos(roll),0],[0,0,1.]])
    def K(a,r):return np.array([[a/36.,0,-.5],[0,-a*r/36.,-.5],[0,0,-1]])
    Hm=K(f,1.)@cast@np.linalg.inv(K(fw,16/9))
    uv=Hm@np.array([[0,0,1],[1,0,1],[0,1,1],[1,1,1]]).T
    uv=uv[:2]/uv[2:3]
    if uv.min()<.0005 or uv.max()>.9995:
        raise RuntimeError((name,n,uv))
    axis=Hm
    mat(pr,'pole',Hm);pr['defocus'].value=bl
    if cam is not None:
        cc=cam.copy()
        cc[:3,:3]=cam[:3,:3]@cast
        return projection(fw,16/9)@np.linalg.inv(cc)
turf=micro(ctx,pr)
def run(name,N,test):
    st=time.time();mode=['flag','goal','stand','final'].index(name)+1
    fname=['behind','westbg','stand','last'][mode-1]
    rgb=loadcv(u/(fname+'.jpg'))
    if name!='stand':rgb=pitchbalance(rgb)
    side=(rgb.shape[1]-rgb.shape[0])//2
    rgb=cv.copyMakeBorder(rgb,side,side,0,0,cv.BORDER_REPLICATE)
    back=texture(ctx,rgb,4)
    if name=='flag':
        tex=texture(ctx,loadcv(u/('crest.jpg' if (u/'crest.jpg').exists() or 'test' not in sys.argv else 'testcrest.jpg')),2)
        mat(flag,'source',projection(ffocal,1)@np.linalg.inv(flocal))
        flag['pattern'].value=1
    pr['image'].value=0;pr['mode'].value=mode
    if not test:write=writer(sys.argv[1],'h',name,W,H)
    for i in ([0,N//2,N-2] if test else range(N)):
        t=i/60;s=i/(N-1)
        dark=1.
        if name=='final':dark=(1.-.37*fade(1.28,2.67,t))*(1.-fade(4.05,4.97,t))
        cam=project(i,[ffocal,gfocal,16.5,18.1][mode-1],s,t,[flocal,gcam,None,None][mode-1],name)
        target=F if mode<=2 else flat
        target.use();target.clear(depth=1.)
        ctx.disable(gl.DEPTH_TEST)
        back.use(0);pr['light'].value=dark;pr['t'].value=t
        turf.use(10)
        bgv.render(gl.TRIANGLES,vertices=3)
        if mode<=2:
            ctx.enable(gl.DEPTH_TEST)
            if name=='flag':
                tex.use(1);mat(flag,'camera',cam)
                flag['time'].value=t
                fvao.render(gl.TRIANGLES)
            else:
                mat(net,'camera',cam);net['eye'].value=tuple(gcam[:3,3]);net['time'].value=t
                nvao.render(gl.TRIANGLES)
            ctx.disable(gl.DEPTH_TEST)
            ctx.copy_framebuffer(flat,F)
        pic=optic.capture(name,t,axis,None,dark)
        if name in ['flag','stand'] and i>N-85:
            put(pic,label('走近球门' if name=='flag' else '回到中线','E',i>=N-5,1.03),W*.5,H*.812,fade(N-85,N-68,i))
        if name=='final' and t>1.65:
            put(pic,title,1920,H*.713+18*(1-fade(1.65,2.3,t)),fade(1.65,2.35,t)*(1-fade(4.0,4.76,t)))
        if i in (0,N//2,N-2) or test:small(pic,f'{name}-{i}')
        if not test:write(pic)
    if not test:write()
    print('SHOT',name,N,time.time()-st,flush=True)
    back.release()
    if mode==1:tex.release()
if __name__=='__main__':
    for name,n in [('flag',210),('goal',210),('stand',240),('final',300)]:
        if 'only' not in sys.argv or name in sys.argv:run(name,n,'test' in sys.argv)




