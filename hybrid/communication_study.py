from time import perf_counter
import itertools
from dataclasses import asdict
import numpy as np
from . import controller as ctl
from .channel import scenarios,Link
from .protocols import session,bb_trial,e91_trial
from .security import toeplitz,authenticate,authenticated,process
from .evidence import table,record,SEED,IDEAL,require


def run(out,profile):
    sessions=[];bell=[];validation=[];timings=[]
    for i,link in enumerate(scenarios()):
        for protocol in ("bb84","e91"):
            for j,attack in enumerate(("none","intercept","invert","wrong_basis" if protocol=="bb84" else "z_measure")):
                started=perf_counter()
                row,extra=session(protocol,link,attack,SEED+100*i+j)
                timings.append(dict(protocol=protocol,link=link.name,attack=attack,seconds=perf_counter()-started))
                sessions.append(row)
                if extra: bell.append(dict(channel=link.name,attack=attack,**extra))
    record(out,"protocol_timings",timings)
    table(out,"qkd_sessions",sessions);table(out,"bell_statistics",bell)
    record(out,"link_parameters",[asdict(link) for link in scenarios()])
    clean=next(r for r in sessions if (r["protocol"],r["channel"],r["attack"])==("bb84","clear","none"))
    require(clean["accepted_bits"]>0,clean)
    for row in sessions:
        if row["channel"]=="closed": require(row["clicks"]==0 and row["accepted_bits"]==0,row)
        if row["attack"]=="intercept" and row["protocol"]=="bb84" and row["channel"]=="clear":
            require(.20<row["qber"]<.30 and row["accepted_bits"]==0,row)
    shots=2048
    for bit,basis,eve in itertools.product((0,1),(0,1),(None,0,1)):
        qc=bb_trial(bit,basis,basis,eve)
        c=IDEAL.run(qc,shots=shots,seed_simulator=SEED).result().get_counts()
        err=sum(n for key,n in c.items() if int(key[0])!=bit)/shots
        expected=.5 if eve is not None and eve!=basis else 0.
        require(abs(err-expected)<.06,(bit,basis,eve,err))
        validation.append(dict(test="bb84",setting=f"{bit},{basis},{eve}",expected=expected,observed=err,shots=shots))
    from .protocols import SET_A,SET_B
    for a,b in itertools.product(range(2),range(3)):
        c=IDEAL.run(e91_trial(a,b),shots=shots,seed_simulator=SEED).result().get_counts()
        corr=sum(n*(1 if key[0]==key[1] else -1) for key,n in c.items())/shots
        expected=float(np.cos(SET_A[a]-SET_B[b]))
        require(abs(corr-expected)<.08,(a,b,corr))
        validation.append(dict(test="e91",setting=f"{a},{b}",expected=expected,observed=corr,shots=shots))
    table(out,"protocol_circuit_checks",validation)
    check_controller(out)


def check_controller(out):
    from .qec import errors,syndrome,checks,recovery
    ref=ctl.Context()
    data=[]
    def put(kind,code,value):
        w=ctl.pack(kind,code,len(data)%256,value)
        data.append((w,ctl.parity(w)))
    # Replay actual syndrome records from circuit measurements.
    import csv
    with (out/"quantum_recovery.csv").open() as f:
        for row in csv.DictReader(f):
            if row["state"]=="bell":
                put(ctl.SYN,ctl.CODES.index(row["code"]),int(row["observed_syn"]))
    # Authenticated sampling transcript from a seeded clean BB84 session.
    from .protocols import bb84
    rng=np.random.default_rng(SEED)
    aa,bb,_,_=bb84(rng,1800,1.,Link(),"none")
    sample=[]
    result=process(aa,bb,rng,trace=sample)
    put(ctl.START,0,0)
    for a,b in sample: put(ctl.SAMPLE,0,(int(a)<<1)|int(b))
    put(ctl.FINAL,0,15 if result["accepted_bits"] else 7)
    for i in range(4): put(ctl.BELL,0,i)
    for code,n in ((4,8),(5,16)):
        for i in range(n): put(ctl.SYN,code,i)
    word=ctl.pack(ctl.SYN,0,31,0)
    data.append((word^1,ctl.parity(word)))
    put(ctl.START,0,0);put(ctl.FINAL,0,15)
    expected=[ctl.decide(ref,w,p) for w,p in data]
    comparisons=[]
    for adaptive in (False,True):
        cycles,actual,ctx=ctl.replay(data,adaptive)
        require(actual==expected and ctx==ref,"controller equivalence")
        table(out,"cycles_"+("adaptive" if adaptive else "fixed"),cycles)
        comparisons.append(dict(mode="adaptive" if adaptive else "fixed",events=len(data),cycles=len(cycles),
                                mean_cycles_per_event=len(cycles)/len(data),fault_latched=int(ctx.fault)))
    table(out,"controller_comparison",comparisons)
    table(out,"controller_vectors",[dict(event=w,parity=p,tag=r[0],operation=r[1],argument=r[2])
                                    for (w,p),r in zip(data,expected,strict=True)])
    rom=[]
    for code in range(8):
        for value in range(256):
            op,arg=ctl.decode_syndrome(code,value)
            rom.append(dict(code=code,value=value,op=op,opcode=ctl.OPS.index(op),arg=arg))
    table(out,"syndrome_rom",rom)
    # Enumerate all single-bit transport flips on a representative frame.
    faultrows=[]
    for index in range(33):
        ctx=ctl.Context()
        mutated=word^(1<<index) if index<32 else word
        bit=ctl.parity(word)^int(index==32)
        got=ctl.decide(ctx,mutated,bit)
        require(got[1]=="FAULT" and ctx.fault,index)
        faultrows.append(dict(flipped_bit=index,expected="FAULT",observed=got[1]))
    for index in range(48):
        model=ctl.Controller()
        if index<24: model.ctx.count^=1<<index
        else: model.ctx.errors^=1<<(index-24)
        model.tick()
        require(model.ctx.fault,index)
        faultrows.append(dict(flipped_bit="internal_"+str(index),expected="STICKY",observed="STICKY"))
    table(out,"controller_faults",faultrows)
