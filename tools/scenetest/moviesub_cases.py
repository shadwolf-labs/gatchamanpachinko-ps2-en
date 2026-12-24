# Mission Failed subtitle: pass/fail scenarios on test_j.bin (run mkstate.py test_j.bin OUT 1 2 first).  moviesub_cases.py OUT
import sys,os,time
sys.path[:0]=['tools','tools/ps2']
import pcsx2_ctl,voicesubs as V
from game import local_path,BOOT
_,info=V.build_block(open(local_path(BOOT),'rb').read(),log=lambda *a:0); L=info['labels']; ST,MREC=L['STATE'],L['MREC']
out=sys.argv[1]; os.makedirs(out,exist_ok=True); p=pcsx2_ctl.Pcsx2('test_j.bin'); ok=True
def check(name,c,extra=''):
    global ok; ok&=bool(c); print('PASS' if c else 'FAIL',name,extra,flush=True)
try:
    p.wait_ready(); r=p.pine.read32; w=p.pine.write32; time.sleep(12); p.load_state(2)
    cnt=lambda:r(0xDE78E4) if r(0xDE78C0)==V.MOVIE_NAME else -1
    vb=lambda:r(V.VBLANKS)
    def scene(i): n=r(V.SCENE); w(n,(r(n)&0xFF000000)|i); w(n+4,r(n+4)&0xFFFFFF00)
    def until(f,s=9):
        t=time.time()
        while time.time()-t<s:
            if f(): return True
            time.sleep(.01)
        return False
    def start():
        scene(0x4260); until(lambda:0<=cnt()<30 and (r(0xDE78D0)>>8)&255==1)
    def full(tag):
        start(); early=False; t=time.time()
        while cnt()<64 and time.time()-t<9: early|=r(ST)!=0
        on=until(lambda:r(ST)==MREC,3); c=cnt(); v=vb(); check(tag+': nothing before the caption, then subtitle',on and not early,'at picture %d'%c)
        return v
    v=full('A full play'); time.sleep(2.5); p.shot(out+'/A.png'); check('A still shown when the movie has ended',r(ST)==MREC and (r(0xDE78D0)>>8)&255==0)
    until(lambda:r(ST)==0); check('A ends after 5 s',290<=vb()-v<=310,'%d vblanks'%(vb()-v)); time.sleep(1); check('A does not come back',r(ST)==0)
    full('B second play'); scene(0x4250); g=until(lambda:r(ST)==0,.5); check('C scene change ends it at once',g); time.sleep(1.5); p.shot(out+'/C.png'); check('C stays off',r(ST)!=MREC)
    start(); until(lambda:cnt()>=35); scene(0x4250); s=False; t=time.time()
    while time.time()-t<3: s|=r(ST)==MREC
    check('D cut short before the caption: never shown',not s)
    full('F third play'); rec=r(L['SUBTAB']+4); w(ST+4,vb()+200); w(ST,rec); time.sleep(.3); p.shot(out+'/F.png'); scene(0x4250); time.sleep(.5); check('F voice line keeps the screen after a scene change',r(ST) not in (0,MREC))
    until(lambda:r(ST)==0); full('E fourth play'); n0=r(V.SCENE)
    for b in ('Down','L1','R1'):
        try: p.press(b,hold=.4,after=.4)
        except Exception as e: print(b,e)
        p.shot(out+'/E_%s.png'%b)
        print(' after',b,'scene',hex(r(r(V.SCENE)))if r(V.SCENE) else None,'subtitle',hex(r(ST)))
    f=r(0x4D3980); time.sleep(1); check('E game still running',r(0x4D3980)>f)
finally: p.stop()
print('ALL PASS' if ok else 'SOME FAILED')
