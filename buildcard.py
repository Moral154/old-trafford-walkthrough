from shots4 import *
c=ctx
W,H=2880,1620
dst=c.simple_framebuffer((W,H),components=4,samples=4)
tmp=c.simple_framebuffer((W,H),components=4)
grid,full=quad(c,"""
uniform float t;
void main(){
    vec2 p=q-.5;
    vec3 a=vec3(.048,.091,.148);vec3 b=vec3(.129,.216,.303);
    float h=clamp(q.y+.17-.68*dot(p,p),0.,1.);
    vec3 color=mix(a,b,t<1.41?h:1.-h);
    float d=max(.01,q.y-.42);
    vec2 g=vec2(p.x*8./d+.32*t,3./d+.23*t);
    vec2 m=abs(fract(g+.5)-.5)/max(vec2(.0001),fwidth(g));
    color+=vec3(.43,.64,.85)*(1.-smoothstep(.1,1.2,min(m.x,m.y)))*.12*smoothstep(.11,.57,d);
    frag=vec4(color,1.);
}""")
wp=c.program(vertex_shader="""#version 330
uniform mat4 M;in vec3 pos;out vec3 xyz;
void main(){xyz=pos;gl_Position=M*vec4(pos,1.);}
""",fragment_shader="""#version 330
in vec3 xyz;out vec4 frag;uniform float scan,amt;
void main(){
    float d=xyz.x-xyz.y*.32+.33*xyz.z;
    float flash=exp(-.14*abs(scan-d));
    float z=smoothstep(scan-1.,scan+22.,d);
    vec3 l=mix(vec3(.54,.737,.914),vec3(.91,.99,1.),flash);
    float a=amt*(1.-z*.78)+flash*.27;
    if(xyz.z<.2&&abs(xyz.x)<52.7&&abs(xyz.y)<34.2)a*=2.24;
    frag=vec4(l,clamp(a,0.,1.));
}""")
idx=0;sets=[[],[],[]];staff=[]
for line in (u/'geometry.tsv').read_text(encoding='utf8').splitlines():
    n,ob,group=line.split('\t');n=int(n)
    a=mesh[idx:idx+n];idx+=n
    if ob.startswith('04 | Hinged') or (ob.startswith('Staff |') and '.' not in ob):
        staff.append(a[(a[:,0,0]<0)&(a[:,0,1]<0)])
    if 'Entry' in group or 'Stepped' in group or 'Seating' in group or 'Finish' in group:continue
    if 'Hybrid' in ob:continue
    if 'Painted' in ob:sets[2].append(a)
    elif 'Stands' in group or 'Detail' in group:sets[0 if n<21000 else 1].append(a)
def arr(j):
    parts=np.concatenate(sets[j],axis=0)
    return c.vertex_array(wp,[(c.buffer(parts.tobytes()),'3f','pos')])
wva=[arr(j) for j in range(3)]
staffprog=c.program(vertex_shader="""#version 330
uniform mat4 M;in vec3 pos;out vec3 xyz;
void main(){xyz=pos;gl_Position=M*vec4(pos,1.);}
""",fragment_shader="""#version 330
in vec3 xyz;out vec4 frag;
void main(){
    float s=.56+.4*dot(normalize(xyz.xy-vec2(-52.5,-34.)),vec2(-.57,.81));
    vec3 co=mix(vec3(.53,.61,.7),vec3(.937,.935,.89),s);
    if(xyz.z>1.217&&xyz.z<1.58)co=vec3(.31,.023,.021)*(.97+s*.71);
    frag=vec4(co,1.);
}""")
staffvao=c.vertex_array(staffprog,[(c.buffer(np.concatenate(staff).tobytes()),'3f','pos')])
mat(flag,'source',projection(ffocal,1)@np.linalg.inv(flocal))
flag['pattern'].value=5
crest=texture(c,loadcv(u/'crest.jpg'),4)
def norm(v):return v/np.linalg.norm(v)
def aim(cam,look,lens):
    z=norm(np.array(cam)-np.array(look))
    x=norm(np.cross([0.,0.,1.],z));y=np.cross(z,x)
    m=np.eye(4);m[:3,:3]=np.stack([x,y,z],axis=1);m[:3,3]=cam
    return projection(lens,16/9)@np.linalg.inv(m)
# One stroke from touchline to centre circle, drawn on the geometry and Z-tested.
def make_path():
    a=np.linspace(-34.,-9.15,96)
    theta=np.linspace(-pi*.5,1.5*pi,192)
    b=np.linspace(-9.15,34.,161)
    x=np.r_[np.zeros_like(a),9.15*np.cos(theta),np.zeros_like(b)]
    y=np.r_[a,9.15*np.sin(theta),b]
    q=np.stack((x,y),1);q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-4]]
    tan=np.gradient(q,axis=0);tan/=np.maximum(np.linalg.norm(tan,axis=1)[:,None],1e-6)
    delta=tan[:,::-1]*np.array([-1.,1.])
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    a=np.column_stack((q,delta,s/s[-1]))
    return np.stack((a,a),1).reshape(-1,5).astype('f4')
trail=c.program(vertex_shader="""#version 330
in vec2 xy;in vec2 dir;in float progress;uniform mat4 world;
out float p;out float edge;
void main(){
    float side=2.*float(gl_VertexID&1)-1.;
    gl_Position=world*vec4(xy+side*dir*1.88,.112,1.);
    edge=side;p=progress;
}""",fragment_shader="""#version 330
uniform float amount;in float edge;in float p;out vec4 frag;
void main(){
    float dist=abs(edge);
    float head=exp(-4200.*pow(abs(p-amount),2.));
    float f=(1.-smoothstep(amount-.004,amount+.002,p))*(.95-.49*smoothstep(.02,.24,amount-p));
    float lum=(exp(-400.*edge*edge)*.93+exp(-6.*dist)*.53)*f;
    lum+=head*exp(-12.*edge*edge)*.90;
    frag=vec4(mix(vec3(.24,.77,1.),vec3(.97,1.,1.),exp(-140.*edge*edge)),lum);
}""")
curvevao=c.vertex_array(trail,[(c.buffer(make_path().tobytes()),'2f 2f 1f','xy','dir','progress')])
def EDraw(M,t):
    mat(trail,'world',M);trail['amount'].value=.01+1.045*fade(-.06,1.395,t)
    c.blend_func=gl.SRC_ALPHA,gl.ONE
    curvevao.render(gl.TRIANGLE_STRIP)

def view(t):
    dst.use();dst.clear(depth=1.);c.disable(gl.DEPTH_TEST|gl.BLEND)
    grid['t'].value=t;full.render(vertices=3)
    if t<1.41:
        ang=t*.333-.51
        r=128.-t*24.
        M=aim([r*sin(ang),-r*cos(ang),83.-17.*t],[0.,0.,4.],25.-1.73*t)
        mat(wp,'M',M);wp['scan'].value=-102.+t*176.
        c.enable(gl.DEPTH_TEST);c.depth_func='<=';c.wireframe=False;dst.color_mask=(False,False,False,False);dst.use()
        for vao in wva:vao.render()
        dst.color_mask=(True,True,True,True);dst.use()
        c.wireframe=True;c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        for vao,a in zip(wva,[.383,.211,.965]):
            wp['amt'].value=a;vao.render()
        c.wireframe=False
        EDraw(M,t)
        c.disable(gl.BLEND|gl.DEPTH_TEST)
    else:
        a=t-1.41
        p=ab['xyz'].mean(0)
        theta=.63*(a-.52)
        look=p+np.array([0,0,-.061])
        origin=flocal[:3,3]
        offset=norm(origin-p)
        rot=np.array([[cos(theta),-sin(theta),0],[sin(theta),cos(theta),0],[0,0,1]])
        cam=look+(1.31-.224*a)*(rot@offset)
        M=aim(cam,look,31.)
        c.enable(gl.DEPTH_TEST)
        mat(staffprog,'M',M);staffvao.render()
        crest.use(5);mat(flag,'camera',M);flag['time'].value=t-2.75;fvao.render()
        c.disable(gl.DEPTH_TEST)
    c.copy_framebuffer(tmp,dst)
    raw=np.empty((H,W,3),'u1');tmp.read_into(raw,components=3,alignment=1)
    if t>1.41:
        v=fade(1.46,2.15,t)
        if v<1:
            l=cv.cvtColor(raw,cv.COLOR_RGB2GRAY)
            raw=cv.addWeighted(raw,.36+.64*v,cv.cvtColor(l,cv.COLOR_GRAY2RGB),.72*(1-v),0)
    return raw
if __name__=='__main__':
    for f in [12,42,74,91,118,146]:
        small(view(f/60),'build-'+str(f))

