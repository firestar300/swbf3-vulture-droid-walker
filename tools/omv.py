import struct,sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from omvdis import dis
def parse(d):
    assert d[:4]==b'VMO\0'
    ver,size,lib,h,w1,w2,ncb=struct.unpack('>7I',d[4:32])
    p=32; cbs=[]
    for i in range(ncb): cbs.append(struct.unpack('>2I',d[p:p+8])); p+=8
    sl=struct.unpack('>I',d[p:p+4])[0]; p+=4
    raw=d[p:p+sl]; strs={}; q=0
    while q<sl:
        e=raw.index(b'\0',q); strs[q]=raw[q:e].decode('latin1'); q=(e-q+3+3)//4*4+q
    p+=sl
    w=struct.unpack('>%dI'%((len(d)-p)//4),d[p:])
    return dict(lib=lib,w1=w1,w2=w2,cbs=cbs,strs=strs,code=w,base=(p-0x10)//4)
if __name__=='__main__':
    for f in sys.argv[1:]:
        r=parse(open(f,'rb').read())
        print('==',f.split('/')[-1],{k:v for k,v in r.items() if k!='code'})
        print('\n'.join(dis(r['code'],0,-r['base'])))
