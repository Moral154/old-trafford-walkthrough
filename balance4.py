from engine4 import *
def pitchbalance(im):
    # Recover cut stems lit only by indirect skylight, using green-channel closing.
    for i in range(im.shape[0]//3,im.shape[0],420):
        start=i-64;end=min(i+484,im.shape[0])
        region=im[start:end]
        r,g,b=cv.split(region)
        grow=cv.morphologyEx(g,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(13,19)))
        high=cv.GaussianBlur(grow,(13,13),3)
        mask=(g.astype('i2')-r>=4)&(g.astype('i2')-b>=6)&(g<126)&(g>4)&(high>22)
        if not mask.any():continue
        delta=np.maximum(0.,np.minimum(high.astype('f4')-g,88.))
        prob=np.clip((g.astype('f4')-r)*.11,0,1)*np.clip((126.-g)*.037,0,1)
        pad=cv.blur(mask.astype('f4'),(15,15))
        prob=prob*np.clip((pad-.4)*2.3,0,1)
        lift=prob*(.67*delta+2.5)
        aa=np.minimum(region+lift[:,:,None]*np.array([.765,1.,.419],np.float32),255.).astype('u1')
        im[i:i+420]=aa[64:484]
    return im
if __name__=='__main__':
    a=pitchbalance(loadcv(u/'a600.jpg'))
    cv.imwrite(str(u/'fix.png'),a[3050:3630,1750:2710,::-1])
    small(a,'fixed')
