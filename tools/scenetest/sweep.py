# sweep.py OUT PART PARTS: every main scene of the machine's screen, started through the game's queue at full speed
import sys,os,time
sys.path[:0]=['tools','tools/ps2']
import numpy as np, pcsx2_ctl
w=np.frombuffer(open('work/disc/SLPS_204.87','rb').read()[0x80:0x80+0x3C1380],'<u4'); u=lambda a:int(w[(a-0x100000)//4])
lists=sorted({u(a) for t in (0x2f90e0,0x2f9270,0x2f9380) for a in range(t,t+0x190,4) if 0x2f0000<=u(a)<0x2fa000}|{0x2f90e0})
ids=[]
for i in range(0,0x64):
    l=u(0x2f90e0+i*4)
    if not 0x2f7000<=l<0x2f90e0: continue
    end=min([x for x in lists if x>l]); 
    for j in range(min(256,(end-l)//4)):
        if 0x2f0000<=u(l+j*4)<0x2f9000: ids.append(i<<8|j)
out,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(out,exist_ok=True); part=ids[k::n]
print('scenes in all',len(ids),'this part',len(part)); p=pcsx2_ctl.Pcsx2('test_j.bin'); t0=time.time(); bad=[]; mov=set()
try:
    p.wait_ready(); r=p.pine.read32; time.sleep(12); p.load_state(2); p.key('O')
    for m,i in enumerate(part):
        n0=r(0xE41C60)
        if not 0x100000<n0<0x2000000: print('no node before',hex(i)); p.key('O'); p.load_state(2); p.key('O'); n0=r(0xE41C60)
        f=r(0x4D3980); p.pine.write32(n0,(r(n0)&0xFF000000)|i); p.pine.write32(n0+4,r(n0+4)&0xFFFFFF00)
        t=time.time()
        while time.time()-t<4 and r(0x4D3980)-f<150: mov.add(r(0xDE78C0)); time.sleep(.03)
        g=r(0x4D3980)-f
        if g<150: bad.append((hex(i),g)); p.shot(out+'/BAD_%04x.png'%i); print('SLOW/STUCK',hex(i),g); p.load_state(2)
        else: p.shot(out+'/s_%04x.png'%i)
        if time.time()-t0>200: print('stopped at',m+1,'of',len(part)); break
finally: p.stop()
print('done',round(time.time()-t0),'s problems',bad,'different movies seen',len(mov-{0}))
