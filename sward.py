from engine4 import *
def micro(c,p):
    im=cv.imread(str(root/'work/realpitch-grass.jpg'),0)
    im=im.astype('f')
    a=im-cv.GaussianBlur(im,(0,0),10)
    a=np.uint8(np.clip(127.5+a*(37./a.std()),0,255))
    tx=texture(c,a[:,:,None],9)
    tx.repeat_x=tx.repeat_y=True;tx.anisotropy=8.
    p['rye'].value=10
    return tx
finish="""
uniform sampler2D rye;
vec3 sward(vec3 a,vec2 p,float amount) {
    float field=smoothstep(.007,.057,a.g-max(a.r,a.b));
    vec2 tc=vec2(p.x*.349,p.y*.333);
    float fine=texture(rye,tc).r-.5;
    float clump=texture(rye,vec2(.501*tc.x+.222*tc.y,.501*tc.y-.222*tc.x)+.1).r-.5;
    float gain=fine*.52+clump*.22;
    vec3 dark=vec3(.036,.046,-.011)*(fine-clump);
    return a+field*amount*(a*gain+dark);
}
"""

