import struct, math, os, sys, shutil
from animfmt import Anim, pack, unpack
SRC=os.path.join(os.environ.get("SWBF3_ASSETS", "DATA/files/assets/bf"), "anim_wi_v21/vehicles/cis/droidfighter") + "/"
OUT=sys.argv[1]
SPLAY=math.radians(20.0)          # each blade, from the wing's centre line (the game: 6)
L_WING,L_LOW,L_UP,R_WING,R_LOW,R_UP=0x429e5f65,0x5cedff02,0x27518e3c,0x37a46e67,0x17117f9f,0xe0731e91
def smooth(u): u=max(0.0,min(1.0,u)); return u*u*(3-2*u)
def lwing(phi): return pack(0,0,math.sin(phi/2))
def rwing(phi): return pack(math.cos(phi/2),-math.sin(phi/2),0)
def splay(sign,th): return pack(0,0,sign*math.sin(th/2))
SIGN={L_LOW:1,L_UP:-1,R_LOW:-1,R_UP:1}
def write(a,name,tracks):
    d=bytearray(a.raw)
    for h,(pf,pk),(rf,rk),A,B in a.bones:
        if h not in tracks: continue
        keys=tracks[h]; assert len(keys)==len(rk),(hex(h),len(keys),len(rk))
        assert all(keys[i][0]<keys[i+1][0] for i in range(len(keys)-1)) and keys[0][0]==0
        o=0x10+4*B+4
        for k,(t,p) in enumerate(keys): struct.pack_into('>HI',d,o+6*k,t,p)
    p=os.path.join(OUT,name); os.makedirs(p,exist_ok=True); open(os.path.join(p,'anim.war'),'wb').write(d)
# ---- take-off: wings level within the first second (the game: they start after 1.1 s, done at 2.0 s)
a=Anim(SRC+'droidfighter_new_take_off/anim.war')
def phi_to(t): return -math.pi/2*smooth((t-0.05)/0.90)
def times(n):  # n keys: 0, an even run to 0.95 s, then two holds
    run=n-3; return [0]+[round(1024*(0.05+0.90*(i+1)/run)) for i in range(run)]+[1536,2013]
tr={}
tr[L_WING]=[(t,lwing(phi_to(t/1024))) for t in times(27)]
tr[R_WING]=[(t,rwing(phi_to(t/1024))) for t in times(25)]
for h,s in SIGN.items():
    tr[h]=[(t,splay(s,SPLAY*f)) for t,f in ((0,1.0),(307,0.4),(614,0.0),(2013,0.0))]   # held closed to the wings' last key: the game blends a track's last key back to its first
write(a,'droidfighter_new_take_off',tr)
# ---- landing: the game's own wing swing, the blades open wider at the end
a=Anim(SRC+'droidfighter_new_landing/anim.war')
tr={}
for h,(pf,pk),(rf,rk),A,B in a.bones:
    if h in SIGN:
        assert len(rk)==4
        tr[h]=[(t,splay(SIGN[h],SPLAY*f)) for t,f in ((0,0.0),(614,0.2),(819,0.8),(1024,1.0))]   # open up to the wings' last key
write(a,'droidfighter_new_landing',tr)
