from motion import *
def look(x,r,yaw,pitch):
    H=blend(I,turn(2,yaw)@turn(0,-pitch),.5)
    n,h=ids['Neck'],ids['Head']
    x=x.copy()
    r=r.copy()
    x[h]=x[n]+H@(x[h]-x[n])
    r[n]=H@r[n]
    r[h]=H@H@r[h]
    return x,r
if __name__=='__main__':
    X,A=restpose()
    for yaw in range(-60,61,5):
        for pitch in [-35,-24,0,24,35]:
            x,r=look(X[0],A[0],yaw,pitch)
            v=skin(x,r)
            h=pairs(v)
            if not len(h):continue
            print(yaw,pitch,len(h),set(map(tuple,labels[h])))
            if len(h):
                for m in set(map(tuple,labels[h])):
                    j=faces[h[(labels[h]==m).all(1)]].ravel()
                    print(m,j.min(),j.max(),V[j].mean(0).round())
