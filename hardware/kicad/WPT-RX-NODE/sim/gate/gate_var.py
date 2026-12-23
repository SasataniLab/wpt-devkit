"""Transient of the real receive-switch circuit (Q1 gate network, TLV6710 comparator with R42 hysteresis,
C_EN release delay) with ngspice. One axis, fixed induced EMF in the coil (weak-coupling model).
usage: python3 gate_tran.py EMF_PK P_LOAD_W [R7 R8 R42 CEN]
Component models are generic (VDMOS fitted to the data-sheet numbers quoted in docs/rx-node/parts.md)."""
import subprocess, sys, os
TVSBV = os.environ.get('TVSBV', '22.1')
E=os.environ.get
LC=float(E('LC','1e-6')); QC=float(E('QC','60')); CP=float(E('CP','300e-12')); CS=float(E('CS','253e-12')); LPAR=float(E('LPAR','0')); NIDLE=int(E('NIDLE','0')); PSTEP=E('PSTEP',''); DCJ=E('DCJ','75p')
RC=2*3.14159265*6.78e6*LC/QC  # SMAJ20A typ; use 22.1 for SMAJ18A max, 24.5 for SMAJ20A max
emf = float(sys.argv[1]); pload = float(sys.argv[2])
R7 = sys.argv[3] if len(sys.argv) > 3 else '10k'
R8 = sys.argv[4] if len(sys.argv) > 4 else '2.2k'
R42 = sys.argv[5] if len(sys.argv) > 5 else '10meg'
CEN = sys.argv[6] if len(sys.argv) > 6 else '1n'
R13 = sys.argv[7] if len(sys.argv) > 7 else '976k'
CV = sys.argv[8] if len(sys.argv) > 8 else '10u'
COLD = len(sys.argv) > 9 and sys.argv[9] == 'cold'
tend = 4e-3
IDLE=''.join(f'''
Li{k} i{k}a i{k}b {LC}
Ri{k} i{k}b i{k}c {RC}
Cpi{k} i{k}c i{k}g {CP}
Rig{k} i{k}a i{k}g 1m
Csi{k} i{k}c i{k}x {CS}
Di{k}1 i{k}x vb DS
Di{k}2 i{k}g vb DS
Di{k}3 0 i{k}x DS
Di{k}4 0 i{k}g DS
Rir{k} i{k}g 0 100meg''' for k in range(NIDLE))
net = f"""* rx-node receive switch
.model DS D(IS=3e-6 N=1.1 RS=0.12 CJO={DCJ} M=0.45 VJ=0.5 BV=110)
.model TVS58 D(IS=1e-12 BV=67 IBV=1m RS=5 CJO=200p)
.model TVS20 D(IS=1e-12 BV={TVSBV} IBV=1m RS=0.6 CJO=600p)
.model Z12 D(IS=1e-13 BV=12 IBV=1m RS=10 CJO=30p)
.model Z56 D(IS=1e-13 BV=5.4 IBV=100u RS=40 CJO=60p)
.model QP VDMOS(pchan VTO=-2.2 KP=4 RD=0.12 RS=0.08 RG=5 CGS=1200p CGDMAX=250p CGDMIN=28p A=0.4 CJO=120p M=0.4 IS=1e-12 RB=0.05 LAMBDA=0.01)
.model QN VDMOS(VTO=1.7 KP=0.4 RD=1 RS=1 RG=10 CGS=20p CGDMAX=6p CGDMIN=1p CJO=10p IS=1e-13)
.model SWC SW(VT=0.5 VH=0 RON=60 ROFF=1e9)
* coil with induced EMF, Cp across coil, Cs in series (coil side), then the bridge
Vemf e1 cb SIN(0 {emf} 6.78e6)
L2 e1 e2 {LC}
Vcoil e2 e3 0
R2 e3 ca {RC}
Cp ca cb {CP}
Cs ca ax {CS}
D1 ax vbr DS
D2 cb vbr DS
{('Lpar vbr vb '+str(LPAR)) if LPAR>0 else 'Rpar vbr vb 1m'}
{IDLE}
D3 0 ax DS
D4 0 cb DS
Rref cb 0 100meg
C4 vb 0 9n
DT4 0 vb TVS58
* receive switch
M1 q1d q1g vb QP
Vq1 q1d vrect 0
R7 vb q1g {R7}
DZ5 q1g vb Z12
R8 q1g q2d {R8}
M2 q2d eng 0 QN
R9 vb eng 470k
DZ6 0 eng Z56
C6 eng 0 {CEN}
R11 eng engmon 2.2meg
R12 engmon 0 2.7meg
* comparator TLV6710 B channel: OUTB low when INB > 0.4 V, about 10 us delay, 5 mV hysteresis
R13 vrect ovs {R13}
R14 ovs 0 22.1k
R42 q2d ovs {R42}
Bcmp cmpraw 0 V = (V(ovs) > (0.4 - 0.005*V(cmpst))) ? 1 : 0
Rd cmpraw cmpd 10k
Cd cmpd 0 1n
Bst cmpst 0 V = V(cmpd) > 0.5 ? 1 : 0
* comparator only works with VDD > 1.8 V
Bpor por 0 V = V(vrect) > 1.8 ? 1 : 0
Rpor por pord 155k
Cpor pord 0 1n
Bgate cmpon 0 V = (V(cmpd) > 0.5 && V(pord) > 0.63) ? 1 : 0
S1 eng 0 cmpon 0 SWC
* VRECT side
C7 vrect 0 {CV} IC={0 if COLD else 12}
Vtv vrect tvk 0
DT7 0 tvk TVS20
Bload vrect 0 I = {pload} * {('(time<2m ? 1 : '+PSTEP+')') if PSTEP else '1'} * V(vrect) / max(V(vrect)*V(vrect), 9)
.options method=gear reltol=2e-3 abstol=1e-9 vntol=1e-5
.ic v(vb)={0 if COLD else 12.5} v(eng)={0 if COLD else 5} v(q1g)={0 if COLD else 2} v(pord)={0 if COLD else 1}
.tran 2n {tend} 0 2n uic
.control
run
let pq1 = (v(vb)-v(vrect))*(-i(vcoil))*0
let iq1 = (v(vb)-v(vrect))
meas tran vrect_max max v(vrect) from=0 to={tend}
meas tran vrect_min min v(vrect) from=1m to={tend}
meas tran vrect_avg avg v(vrect) from=1m to={tend}
meas tran vb_max max v(vb) from=0 to={tend}
meas tran vb_avg avg v(vb) from=1m to={tend}
let pm1 = (v(vb)-v(vrect))*i(vq1)
let vgs = v(q1g)-v(vb)
let pcoil = i(vcoil)*i(vcoil)*{RC}
meas tran pcoil_avg avg pcoil from=1m to={tend}
let pld = v(vrect)*i(vq1)
meas tran pin_avg avg pld from=1m to={tend}
meas tran pq1_avg avg pm1 from=1m to={tend}
meas tran pq1_pk max pm1 from=1m to={tend}
let pr8 = (v(q1g)-v(q2d))*(v(q1g)-v(q2d))/{R8.replace('k','e3')}
meas tran pr8_avg avg pr8 from=1m to={tend}
meas tran pr8_pk max pr8 from=1m to={tend}
let ptvs = v(vb)*(-i(vcoil))*0
let ptv = v(vrect)*i(vtv)
meas tran ptvs_avg avg ptv from=0 to={tend}
meas tran itvs_pk max i(vtv) from=0 to={tend}
meas tran ptvs_late avg ptv from=2m to={tend}
meas tran vrect_end find v(vrect) at={tend*0.999}
meas tran icoil_rms rms i(vcoil) from=1m to={tend}
meas tran t1 when v(eng)=2.5 fall=3 from=1m
meas tran t2 when v(eng)=2.5 fall=4 from=1m
meas tran eng_avg avg v(eng) from=1m to={tend}
meas tran vgs_min min vgs from=1m to={tend}
quit
.endc
.end
"""
open('gate.cir', 'w').write(net)
r = subprocess.run(['ngspice', '-b', 'gate.cir'], capture_output=True, text=True)
out = {}
for line in (r.stdout + r.stderr).splitlines():
    if '=' in line and line.split('=')[0].strip() in ('vrect_max','vrect_min','vrect_avg','vb_max','vb_avg','pq1_avg','pq1_pk','pr8_avg','pr8_pk','icoil_rms','t1','t2','eng_avg','vgs_min','pcoil_avg','pin_avg','ptvs_avg','itvs_pk','ptvs_late','vrect_end'):
        k, v = line.split('=')[0].strip(), line.split('=')[1].split()[0]
        out[k] = float(v)
    elif 'rror' in line or 'failed' in line:
        print('  !', line.strip()[:150])
per = (out.get('t2', 0) - out.get('t1', 0)) if 't2' in out and 't1' in out else None
print(f"EMF {emf} V, load {pload} W, R7 {R7} R8 {R8} R42 {R42} CEN {CEN} R13 {R13} CVRECT {CV} {'cold start' if COLD else ''}")
print("  VRECT min/avg/max %.2f / %.2f / %.2f V   VB avg/max %.1f / %.1f V" % (out.get('vrect_min',-1), out.get('vrect_avg',-1), out.get('vrect_max',-1), out.get('vb_avg',-1), out.get('vb_max',-1)))
print("  VRECT TVS avg(0-4ms) %.3f W = %.1f mJ, avg after 2 ms %.4f W, peak %.2f A, VRECT at end %.2f V" % (out.get("ptvs_avg",-1), out.get("ptvs_avg",-1)*tend*1e3, out.get("ptvs_late",-1), out.get("itvs_pk",-1), out.get("vrect_end",-1)))
print("  Q1 loss avg %.3f W (peak %.1f W)   R8 avg %.3f W (peak %.2f W)   coil %.2f A rms   EN_G avg %.2f V   coil loss %.2f W  delivered %.2f W  cycle %s" % (out.get('pq1_avg',-1), out.get('pq1_pk',-1), out.get('pr8_avg',-1), out.get('pr8_pk',-1), out.get('icoil_rms',-1), out.get('eng_avg',-1), out.get('pcoil_avg',-1), out.get('pin_avg',-1), ('%.0f us' % (per*1e6)) if per else 'none'))
