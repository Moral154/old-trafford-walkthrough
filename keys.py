from engine4 import *
@lru_cache(None)
def panel(pressed):
    im=Image.new('RGBA',(690,311));d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,4,686,307),radius=63,fill=(7,21,34,221),outline=(214,230,253,65),width=3)
    for x,y,l in [(242,94,'W'),(122,215,'A'),(242,215,'S'),(362,215,'D')]:
        hit=(l=='W' and pressed)
        if hit:
            glow=Image.new('RGBA',im.size)
            ImageDraw.Draw(glow).rounded_rectangle((x-56,y-56,x+56,y+56),17,fill=(53,187,255,234))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(24)))
        d.rounded_rectangle((x-48,y-49,x+48,y+48),radius=18,fill='#78d6ff' if hit else '#fafafa')
        d.text((x,y-4),l,font=font(55,'segoeuib.ttf'),fill='#0b1722',anchor='mm')
    d.text((515,144),'前进',font=font(60),fill='#ffffff',anchor='mm')
    return im
def wasd(pic,t):
    p=fade(.02,.55,t)
    w=round(686-196*p)
    k=panel(t>=-.08).resize((w,round(w*311/690)),Image.Resampling.LANCZOS)
    put(pic,k,1920-p*1310,1755+p*171,fade(-.86,-.67,t)*(1.-fade(1.18,1.62,t)))

