from engine4 import *
Q='带我走进老特拉福德球场'
T=[.43,.58,.73,.87,1.1,1.26,1.39,1.55,1.71,1.93,2.08]
black='#131414';mist='#747778'
def screen(k,test=False):
    global d
    v=k=='v';w,h=size(k);a=w/1260 if v else w/2240
    W,H=w/a,h/a
    side=0 if v else 400
    cx=(W+side)/2
    def X(n):return round(a*n)
    def box(x,y,z,b):return X(x),X(y),X(z),X(b)
    def txt(x,y,s,px=25,c=black,anc='lm',bold=False,eng=False):
        f=('segoeuib.ttf' if bold else 'segoeui.ttf') if eng else ('msyhbd.ttc' if bold else 'msyh.ttc')
        d.text((X(x),X(y)-X(px*.03)),s,c,font=font(X(px),f),anchor=anc)
    def line(points,stroke=2,c=black):
        d.line([(X(x),X(y)) for x,y in points],fill=c,width=X(stroke),joint='curve')
    def rec(x,y,r,b,rad,fill,ol=None,stroke=1.7):
        d.rounded_rectangle(box(x,y,r,b),radius=X(rad),fill=fill,outline=ol,width=X(stroke))
    def dot(x,y,r,fill=black,ol=None,stroke=2):
        d.ellipse(box(x-r,y-r,x+r,y+r),fill=fill,outline=ol,width=X(stroke))
    def plus(x,y,r,st=2,c=black):
        line([(x-r,y),(x+r,y)],st,c);line([(x,y-r),(x,y+r)],st,c)
    def logo(x,y,S):
        # Codex cloud, hand-traced as a continuous Bezier outline.
        pts=[]
        for anchors in [[(-25,23),(-46,23),(-47,0),(-29,-4)],[(-29,-4),(-24,-33),(7,-33),(20,-10)],[(20,-10),(47,-14),(49,23),(25,23)]]:
            A=np.array(anchors)
            for t in np.arange(51)/50:
                p=np.array([(1-t)**3,3*(1-t)**2*t,3*t**2*(1-t),t**3])@A
                pts.append((x+S*p[0],y+S*p[1]))
        line(pts+[pts[0]],6.3*S)
        line([(x+S*i,y+S*j) for i,j in [(-17,0),(-8,7.5),(-17,15)]],5.5*S);line([(x-3*S,y+15*S),(x+11*S,y+15*S)],5.7*S)
        for i,j in [(-17,0),(-17,15),(-3,15),(11,15)]:dot(x+i*S,y+j*S,S*2.6)
    def folder(x,y):
        line([(x-11,y+8),(x-11,y-8),(x-4,y-8),(x-1,y-5),(x+11,y-5),(x+11,y+8),(x-11,y+8)],2)
    def pencil(x,y):
        line([(x+2,y-8),(x-10,y-8),(x-10,y+10),(x+8,y+10),(x+8,y)],2)
        line([(x-4,y+4),(x-3,y),(x+6,y-10),(x+10,y-6),(x,y+3),(x-4,y+4)],2)
    def header(active=False):
        im=Image.new('RGB',(w,h),'#fafbfb')
        global d
        d=ImageDraw.Draw(im)
        rec(0,0,W,50 if not v else 82,0,'#f7f8f8')
        def scale(px):return px*1.44 if v else px
        ix,iy=(56,40) if v else (38,21)
        rec(ix-scale(11),iy-scale(8),ix+scale(11),iy+scale(8),scale(1.5),None,black,scale(2))
        line([(ix-scale(4),iy-scale(7)),(ix-scale(4),iy+scale(7))],scale(2))
        for idx in range(2):
            x=ix+scale(53+idx*35);r=scale(6)*(-1 if idx==0 else 1)
            line([(x-r/2,iy-scale(9)),(x+r/2,iy),(x-r/2,iy+scale(9))],scale(2.3))
        for j,n in enumerate(['文件','编辑','视图','帮助']):txt(ix+scale(139+73*j),iy,n,scale(22))
        if not v:
            rec(0,50,side,H,0,'#f3f4f4')
            txt(31,93,'Codex',35,black,'lm',True,True)
            ys=[170,234,299,363,428]
            if not active:rec(18,140,386,201,18,'#eaebeb')
            for j,n in enumerate(['新对话','搜索','应用','自动化','技能']):txt(79,ys[j],n,24)
            x=49;pencil(x,ys[0])
            dot(47,232,8.5,None,black,2.2);line([(53,238),(60,245)],2.4)
            for i in (-9,2):
                for j in (-9,2):rec(x+i,299+j,x+i+7,306+j,1,None,black,1.8)
            dot(49,363,10,None,black,2.2);line([(49,357),(49,364),(54,366)],2)
            rec(39,419,60,437,1,None,black,2);line([(43,424),(46,427),(43,431)],1.8);line([(48,431),(55,431)],1.8)
            txt(33,510,'项目',23,mist);plus(364,511,10,2,mist)
            folder(49,573);txt(79,573,'创作空间',24)
            txt(33,669,'最近对话',23,mist);txt(43,732,'枕着一颗星',23)
            if active:rec(18,704,386,764,17,'#e7e8e8');txt(42,734,Q,23)
            dot(56,H-57,23,'#39444d');txt(56,H-57,'C',23,'white','mm',False,True);txt(95,H-57,'个人空间',24)
        else:
            txt(52,157,'Codex',59,black,'lm',True,True)
            txt(638,158,'创作空间',35,mist,'mm')
            for i in [-1,0,1]:dot(1167+20*i,157,4.6)
        if active and not v:
            txt(side+44,95,'老特拉福德球场',26,black,'lm',True)
            txt(side+260,95,'创作空间',23,mist)
            for i in range(3):dot(W-86+10*i,94,2.35)
        return im
    return header()
