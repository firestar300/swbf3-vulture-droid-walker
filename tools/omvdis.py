import struct,pickle,sys
F=pickle.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'ctxfuncs.pkl'),'rb'))
NOARG={0x07:'I2F',0x08:'F2I',0x20:'BOOL',0x21:'FBOOL',0x0a:'ADD',0x0b:'SUB',0x0c:'MUL',0x0d:'DIV',0x0e:'FADD',0x0f:'FSUB',0x10:'FMUL',0x11:'FDIV',0x12:'NEG',0x13:'FNEG',0x14:'EQ',0x15:'NE',0x16:'CMP16',0x17:'CMP17',0x18:'CMP18',0x19:'CMP19',0x1a:'FEQ',0x1b:'FNE',0x1c:'FCMP1c',0x1d:'FCMP1d',0x1e:'FCMP1e',0x1f:'FCMP1f',0x22:'AND',0x23:'OR',0x24:'NOT',0x2b:'RET',0x2d:'END',0x33:'OP33',0x28:'YIELD'}
ARG={0x00:'PUSH',0x01:'NATIVE',0x02:'LIBCALL',0x03:'JMP',0x25:'JZ',0x26:'JNZ',0x05:'GLOAD',0x2f:'LLOAD',0x31:'PEEK',0x06:'GSTORE',0x2e:'LSTORE',0x30:'POKE',0x27:'POPN',0x09:'OP09',0x29:'OP29',0x2a:'CALL',0x2c:'OP2c',0x3b:'NOP1'}
def dis(w,start=0,base=0):
    i=start;out=[]
    while i<len(w):
        o=w[i]
        if o in NOARG: out.append('%4d %s'%(i-base,NOARG[o])); i+=1
        elif o in ARG and i+1<len(w):
            a=w[i+1]; x=''
            if o==1 and a<len(F): x=' ; '+F[a][0]+'('+F[a][1]+')'
            if o==0:
                f=struct.unpack('>f',struct.pack('>I',a))[0]
                x=' ; %g'%f if 1e-6<abs(f)<1e9 else ''
            out.append('%4d %s %d (0x%x)%s'%(i-base,ARG[o],a if a<0x80000000 else a-(1<<32),a,x)); i+=2
        else: out.append('%4d ?? %08x'%(i-base,o)); i+=1
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); off=int(sys.argv[2],0)
    w=struct.unpack('>%dI'%((len(d)-off)//4),d[off:off+(len(d)-off)//4*4])
    print('\n'.join(dis(w)))
