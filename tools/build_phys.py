"""cis_droidfighter_phys: groundClearanceNeededForTakeOffAnim (the class default is 2.0, measured from
offsetForHeightCheck = -7): the take-off animation starts as the droid leaves the ground."""
import sys, os, struct
sys.path.insert(0, os.environ.get('RES_MOD_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')))
import res_mod as R
B=os.path.join(os.environ.get("SWBF3_ASSETS", "DATA/files/assets/bf"), "embed_wi_v4/data/bf") + "/"
out=sys.argv[1]; VALUE=sys.argv[2]
R.set_templates(R.War(B+"templates.war"))
def load(b): return R.GWar(b,'vehicle_descriptions.war')
def find(g,path):
    roff=0
    for name in path:
        for h,v,p in g.fields(roff)[1]:
            if (h>>24)&~2==0x20 and g.keyname(h)==name: roff=v; break
        else: raise KeyError(name)
    return roff
g=load(open(B+"mgrsetup/vehicle_descriptions.war",'rb').read())
P=('VehicleDescriptions','physics_flying','cis_droidfighter_phys')
roff=find(g,P)
m=R.Merger(g)
EXTRA=dict(x.split('=') for x in sys.argv[3:])   # more fields: key=value
nds=[R.Node('F',key='groundClearanceNeededForTakeOffAnim',val=VALUE)]+[R.Node('F',key=k,val=v) for k,v in EXTRA.items()]
m.diff=lambda r,items,path,edits: edits.append(('add',roff,nds,'/'.join(P),set()))
m.run([])
b=g.bytes()
g2=load(b)
def dump(g):
    def walk(n): return (n[1],[(k,t&~2,walk(v) if isinstance(v,tuple) and v[0]=='rec' else v) for k,t,v in n[2]])
    return walk(g.root())
a0=dump(load(open(B+"mgrsetup/vehicle_descriptions.war",'rb').read())); a1=dump(g2)
# the only difference: the new field
def strip(n,path=()):
    cls,fl=n; out=[]
    for k,t,v in fl:
        if path==P and (k=='groundClearanceNeededForTakeOffAnim' or k in EXTRA): print('new field:',k,hex(t),v); continue
        out.append((k,t,strip(v,path+(k,)) if isinstance(v,tuple) and len(v)==2 and isinstance(v[1],list) else v))
    return (cls,out)
assert strip(a1)==strip(a0) and a1!=a0
os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(b); print('written',out,len(b))
