# mkstate.py IMAGE OUT DEMOSLOT PLAYSLOT
import sys,os,time
sys.path[:0]=['tools','tools/ps2']
import pcsx2_ctl
img,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(out,exist_ok=True)
p=pcsx2_ctl.Pcsx2(img); t=time.time()
try:
    p.wait_ready(); r=p.pine.read32; p.key('O')
    while r(0x25BE18)<5700 and time.time()-t<70: time.sleep(.1)
    p.key('O'); print('demo at',round(time.time()-t),'s vbl',r(0x25BE18)); p.shot(out+'/s00.png'); p.save_state(a)
    for i,k in enumerate(['Start','Circle','Circle','Circle']):
        p.press(k,hold=.3); time.sleep(4); p.shot(out+'/s%02d.png'%(i+1))
    time.sleep(5); p.shot(out+'/s08.png'); p.save_state(b); print('done',round(time.time()-t))
finally: p.stop()
