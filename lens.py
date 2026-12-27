from engine4 import *
class Lens:
    def __init__(self,c):
        self.c=c;self.sz=(3840,2160)
        self.img=c.texture(self.sz,4)
        self.img.repeat_x=self.img.repeat_y=False
        self.fb=c.framebuffer([self.img],c.depth_renderbuffer(self.sz))
        self.out=c.simple_framebuffer(self.sz,4)
        self.blur=c.texture((960,540),4)
        self.blur.repeat_x=self.blur.repeat_y=False
        self.bf=c.framebuffer([self.blur])
        self.bp,self.bv=quad(c,"""
uniform sampler2D src;
void main(){
    vec2 e=1./vec2(textureSize(src,0));
    vec3 a=(texture(src,q-e).rgb+texture(src,q+e).rgb+texture(src,q+vec2(e.x,-e.y)).rgb+texture(src,q+vec2(-e.x,e.y)).rgb)*.25;
    frag=vec4(a*a,1.);
}""")
        self.p,self.va=quad(c,"""
uniform sampler2D src,dep,veiling;
uniform float time,ev,black;
uniform mat4 vel;
uniform mat3 pan;
uniform int walk;
void main(){
    vec2 pix=1./vec2(textureSize(src,0));
    vec2 xy=q-.5;float d=dot(xy,xy*vec2(1.,.3164));
    vec2 uv=.5+xy*(.995-.029*d);
    float z=texture(dep,uv).x;
    vec4 pr=vel*vec4(vec3(uv,z)*2.-1.,1.);
    vec3 r=pan*vec3(uv,1.);
    vec2 delta=((walk==1)?pr.xy/pr.w*.5+.5:r.xy/r.z)-uv;
    delta*=.41;
    delta*=min(1.,10./(length(delta/pix)+.0001));
    vec3 col=texture(src,uv).rgb;
    vec3 blur=col*1.13;
    for(int j=1;j<5;++j){
        vec2 v=delta*(.113*float(j));
        blur+=texture(src,uv+v).rgb+texture(src,uv-v).rgb;
    }
    col=blur/9.13;
    vec2 fringe=pix*xy*d*1.77;
    col.r=mix(col.r,texture(src,uv+fringe).r,.51);
    col.b=mix(col.b,texture(src,uv-fringe).b,.62);
    vec3 nearGlow=textureLod(veiling,uv,1.4).rgb;
    vec3 farGlow=textureLod(veiling,uv,4.8).rgb;
    float luma=dot(col,vec3(.2126,.7152,.0722));
    float gl=dot(farGlow,vec3(.22,.7,.08));
    col=mix(col,sqrt(nearGlow),.063);
    col=col*(1.-.026*luma)+.020*nearGlow+.016*farGlow+.014*gl;
    float body=smoothstep(.01,.42,luma)*(1.-smoothstep(.66,1.,luma));
    col=mix(vec3(luma),col,.938+.033*body);
    float ground=smoothstep(.012,.083,col.g-max(col.b,col.r));
    col+=vec3(.020,.016,-.007)*ground;
    col+=vec3(.017,.022,.030)*pow(max(0.,1.-luma),3.)*black;
    col*=vec3(1.011,1.002,.995)+vec3(.013,.001,-.019)*luma;
    col*=exp2(ev*.46)*(1.043-.32*d*d-.088*d);
    col=max(vec3(0.),col-.003*body);
    vec3 top=max(col-.79,vec3(0.));
    col=col-top+top/(1.+top*1.72);
    vec3 noise=fract(vec3(gl_FragCoord.xyx)*vec3(.1031,.1030,.0973)+fract(time*.129));
    noise+=dot(noise,noise.yzx+33.33);
    col+=.009*(fract((noise.x+noise.y)*noise.z)-.5)*(.67+body*.52)*black;
    frag=vec4(col,1.);
}""")
        self.bp['src'].value=6
        for i,k in enumerate(('src','dep','veiling')):self.p[k].value=6+i
        self.prev={}
    def capture(self,key,t,cam,depth=None,dark=1.):
        p=self.p
        self.img.use(6);self.bf.use();self.bv.render(gl.TRIANGLES,vertices=3)
        self.blur.build_mipmaps(max_level=5);self.blur.use(8)
        self.out.use()
        old,pt=self.prev.get(key,(cam,t))
        if abs(t-pt)>.024:old=cam
        self.prev[key]=(cam,t)
        if depth is not None:
            depth.use(7);p['walk'].value=1
            mat(p,'vel',old@np.linalg.inv(cam));mat(p,'pan',np.eye(3))
            ev=.42-.51*fade(3.82,6.01,t)+.12*fade(5.88,8.6,t)
        else:
            self.img.use(7);p['walk'].value=0
            mat(p,'pan',np.linalg.inv(old)@cam);mat(p,'vel',np.eye(4))
            ev={'flag':.077,'goal':.030,'stand':.093,'final':-.055}[key]
        p['time'].value=t;p['ev'].value=ev;p['black'].value=dark
        self.va.render(gl.TRIANGLES,vertices=3)
        ret=np.empty((2160,3840,3),'u1')
        self.out.read_into(ret,components=3,alignment=1)
        return ret

