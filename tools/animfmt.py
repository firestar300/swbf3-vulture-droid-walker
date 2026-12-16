import struct
class Anim:
    def __init__(s,p):
        d=open(p,'rb').read(); s.raw=d
        s.fix=struct.unpack('>I',d[:4])[0]
        s.nb=struct.unpack('>H',d[0x12:0x14])[0]
        s.t0,s.t1=struct.unpack('>ff',d[0x18:0x20])
        s.bones=[]
        for i in range(s.nb):
            h,a,b=struct.unpack('>IHH',d[0x34+8*i:0x3c+8*i])
            s.bones.append((h,s.pos(0x10+4*a),s.rot(0x10+4*b),a,b))
    def pos(s,o):
        d=s.raw; n,f=struct.unpack('>HH',d[o:o+4]); return f,[struct.unpack('>4H',d[o+4+8*k:o+12+8*k]) for k in range(n)]
    def rot(s,o):
        d=s.raw; n,f=struct.unpack('>HH',d[o:o+4]); ks=[]
        for k in range(n):
            t,p=struct.unpack('>HI',d[o+4+6*k:o+10+6*k]); ks.append((t,p))
        return f,ks
def unpack(p):
    a=((p>>22)-512)/511.0; b=(((p>>11)&0x7ff)-1024)/1023.0; c=((p&0x7ff)-1024)/1023.0
    return a,b,c
def pack(a,b,c):
    A=max(0,min(1023,round(a*511)+512)); B=max(0,min(2047,round(b*1023)+1024)); C=max(0,min(2047,round(c*1023)+1024))
    return (A<<22)|(B<<11)|C
if __name__=='__main__':
    import sys
    a=Anim(sys.argv[1]); print(a.nb,a.t0,a.t1,hex(a.fix))
    for h,(pf,pk),(rf,rk),A,B in a.bones:
        print('%08x pos %04x %s'%(h,pf,[(t,x-0x7fff,y-0x7fff,z-0x7fff) for t,x,y,z in pk]))
        print('   rot %04x n=%d'%(rf,len(rk)), ' '.join('%d:(%.3f,%.3f,%.3f)'%((t,)+unpack(p)) for t,p in rk))
