import draw5 as m
from draw5 import *
prev=loadcv(u/'entry-h.png')
def bubble(cx,y,text,z):
    fs=12*z
    right=cx
    l=right-fs*(1.82+len(text))
    rec(l,y-fs*1.2,right,y+fs*1.2,fs*.92,'#eeefef')
    txt(right-fs*.85,y,text,fs,ink,'rm')
def icons(x,y,z,more=True):
    color='#909292'
    for dx in [0,2.9]:
        rec(x+dx*z,y+(dx-4)*z,x+(dx+6.2)*z,y+(dx+2.4)*z,.33*z,None,color,.68*z)
    x+=25*z
    line([(x-4*z,y-1*z),(x-4*z,y+5*z),(x+4*z,y+5*z),(x+4*z,y-1*z)],.72*z,color)
    line([(x,y+1.5*z),(x,y-5*z)],.72*z,color)
    line([(x-3*z,y-2*z),(x,y-5*z),(x+3*z,y-2*z)],.71*z,color)
    if more:
        for j in [17,21,25]:dot(x+j*z,y,.93*z,color)
def composite(arr,source,left,top,width,r,prog=-1.):
    a,b=px(left),px(top)
    ww=px(width);hh=round(ww*9/16);e=px(r)
    if b+hh<=0 or a+ww<=0 or b>=h or a>=w:return
    lo=max(0,-b);hi=min(h-b,hh);xl=max(-a,0);xr=min(w-a,ww)
    if (ww,hh)==(w,h) and b==0 and a==0:
        arr[:]=source
        return
    region=arr[b+lo:b+hi,a+xl:a+xr]
    fy,fx=hh/source.shape[0],ww/source.shape[1]
    cv.warpAffine(source,np.array([[fx,0,.5*fx-.5-xl],[0,fy,.5*fy-.5-lo]]),(xr-xl,hi-lo),dst=region,flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    if e>0:
        for i in range(2):
            for j in range(2):
                x=(ww-e)*i-xl;y=(hh-e)*j-lo
                if x+e<=0 or y+e<=0 or x>=xr-xl or y>=hi-lo:continue
                offX,offY=max(0,-x),max(0,-y)
                sub=region[max(y,0):min(y+e,hi-lo),max(x,0):min(x+e,xr-xl)]
                Y,X=np.ogrid[:sub.shape[0],:sub.shape[1]]
                mask=(np.sqrt((X+offX-e*(1-i)+.5)**2+(Y+offY-e*(1-j)+.5)**2)-e+.5).clip(0,1)[:,:,None]
                sub[:]=sub*(1-mask)+250*mask
    if prog>=0:
        s=ww/572.;by=hh-round(10*s)-lo;mini=round(14*s);end=ww-mini
        x0=mini-xl;x1=end-xl
        if by>=0 and by<region.shape[0]:
            cv.line(region,(x0,by),(x1,by),(103,124,141),max(1,round(s*1.12)),cv.LINE_AA)
            cv.line(region,(x0,by),(round(x0+(x1-x0)*prog),by),(247,252,254),max(1,round(s*1.52)),cv.LINE_AA)
def story(t):
    frame()
    # Model building, wide conversation, follow-up, then a macro shot of the short answer.
    z=interp(t,(5.64,1.33),(6.78,1.393),(8.34,1.348),(9.,1.302),(9.97,1.),(10.15,1.),(10.89,1.519),(11.95,1.519),(12.36,1.382),(12.50,1.382),(12.94,3.92),(13.38,3.92),(13.65,2.46),(14.09,1.501),(14.58,784/420))
    xx=interp(t,(12.45,392),(12.96,982),(13.38,982),(13.71,392))
    cy=interp(t,(5.64,239),(9.,234),(9.96,214),(10.12,214),(10.88,34),(11.96,34),(12.35,7),(12.5,7),(12.96,-665.91),(13.39,-665.91),(13.66,-50),(14.065,220.5))
    if t>=14.58:z=784/420;cy=220.5
    left=xx-210*z;top=cy-118.125*z;right=xx+210*z
    y2=cy+118.125*z
    active=t<9.62
    if t<13.83:
        if top-38*z>=0:bubble(right,top-60*z-42*(1.-fade(8.9,9.97,t)),Q,z)
        y=top-20*z
        if y>-20:
            logo(left+8*z,y,17.8*z)
            if active:
                pct=interp(t,(5.55,0),(6.28,14),(6.73,31),(7.05,39),(7.7,56),(8.14,65),(8.72,86),(9.54,100))
                a=t*320.
                m.d.arc(bbox(left+26*z,y-4.75*z,left+35.5*z,y+4.75*z),a,a+258,'#485054',width=px(.86*z))
                desc='正在构建球场与看台' if t<7.05 else ('正在模拟角旗与风向' if t<8.18 else '正在渲染草坪与光影')
                txt(left+43*z,y,desc,11*z,'#444849')
                txt(right-3*z,y,str(round(pct))+'%',10.3*z,mute,'rm',False,True)
            else:
                tick(left+31*z,y,.47*z,'#515855');txt(left+43*z,y,'已完成',11*z,'#474a4c')
        if t>=9.62:
            icons(left+3*z,y2+17*z,z)
    if t<12.03:
        n=sum(t>=x for x in times2)
        bx,by=prompt(xx,y2+38*z,432*z,ask[:n],10.48<=t<12.,True,11.96<=t<12.04)
    elif t<13.76:
        bubble(right,y2+57*z,ask,z)
        yy=y2+88*z
        if t>=12.32:
            yy=y2+88*z+20*z*fade(12.32,12.55,t)
        if t>=12.45:
            # The camera accelerates towards the answer, then lifts onto the stadium preview.
            p=fade(12.45,12.96,t)
            ax=left+9*z
            ay=yy
            logo(ax,ay,19.5*z)
            txt(ax+20*z,ay,'按 W。',17.6*z,ink,'lm',True)
            icons(ax+22*z,ay+25*z,.72*z,False)
        else:
            logo(left+10*z,yy,19.5*z)
            dot(left+37*z,yy,3*z,ink)
        if t<12.6:prompt(xx,yy+72*z,432*z,'',False)
    arr=np.asarray(m.im).copy()
    dark=t-5.64
    if dark<2.54:
        source=buildcard.view(max(0.,dark))
    else:
        source=prev
        if t<9.49:
            size=round(208*(1.-fade(8.18,9.48,t)))
            source=prev[round(size*.5625):2160-round(size*.5625),size:3840-size]
    prog=pct*.01 if active else -1.
    composite(arr,source,left,top,420*z,(9*z)*(1.-fade(13.57,14.4,t)),prog)
    if t>=9.62 and t<12.03:
        mx=interp(t,(9.62,539),(10.16,516),(10.71,401),(11.25,423),(11.91,bx-4))
        my=interp(t,(9.62,232),(10.16,259),(10.71,355),(11.42,344),(11.91,by-6))
        m.im=Image.fromarray(arr);m.d=ImageDraw.Draw(m.im)
        pointer(mx,my,.63*z,t>11.96);arr=np.array(m.im)
    if t<5.82:cv.addWeighted(arr,fade(5.63,5.82,t),np.full_like(arr,250),1.-fade(5.63,5.82,t),0,arr)
    if t>14.02:wasd(arr,t-15)
    return arr
def main(test):
    t0=time.time()
    if not test:encode=writer(sys.argv[1],'h','chat',w,h)
    points=[0,20,60,121,156,185,206,220,237,254,266,321,356,388,408,425,459,488,530,585,613,666,701,734,746,779,810,833,855,899]
    for i in (points if test else range(900)):
        t=i/60.
        a=home(t) if t<5.64 else story(t)
        if t<14.06:
            k=1.-fade(13.65,14.06,t)
            f=font(43)
            ret=Image.new('RGBA',(219,82))
            ImageDraw.Draw(ret).text((109,37),'操作演示',font=f,fill=(119,122,124,220),anchor='mm')
            put(a,ret,3651,109,k)
        if i in points:small(a,'op-'+str(i),.25)
        if not test:encode(a)
        if i%60==0:print('OPEN',i,round(time.time()-t0,2),flush=True)
    if not test:encode()
    print("OPENING READY",time.time()-t0,flush=True)
if __name__=='__main__':main('test' in sys.argv)


