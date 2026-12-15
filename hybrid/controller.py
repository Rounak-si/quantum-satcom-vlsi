"""Cycle model of a one-event controller. QKD post-processing is an authenticated host service."""
from dataclasses import dataclass
from .qec import WIDTH,recovery
from .classical import POSITIONS

CODES=tuple(WIDTH)+("hamming","secded")
SYN,SAMPLE,BELL,FINAL,START = range(5)
OPS=("KEEP","X","Y","Z","XZ","APPLIED","UNCORRECTABLE","SIFT","DROP","RELEASE","REJECT","FAULT","START")
MAX=(1<<24)-1


def pack(kind,code,tag,value):
    if not (0<=kind<16 and 0<=code<8 and 0<=tag<256 and 0<=value<256):
        raise ValueError("field out of range")
    return kind<<28 | code<<25 | tag<<17 | value


def fields(word):
    return word>>28,(word>>25)&7,(word>>17)&255,word&255


def parity(word):
    return word.bit_count()&1


def decode_syndrome(code,value):
    if code<4:
        from .qec import checks
        if value >= 1<<len(checks(CODES[code])): return "FAULT",0
        if not value: return "KEEP",0
        decision=recovery(CODES[code]).get(value)
        return decision if decision else ("UNCORRECTABLE",0)
    if code not in (4,5) or value>=(8 if code==4 else 16): return "FAULT",0
    address,odd=value&7,value>>3
    if code==5 and not odd: return ("UNCORRECTABLE",0) if address else ("KEEP",0)
    if address: return "APPLIED",POSITIONS.index(address)
    return ("APPLIED",7) if odd else ("KEEP",0)


@dataclass
class Context:
    qber_bp:int=1100
    min_sample:int=128
    count:int=0
    errors:int=0
    fault:bool=False
    active:bool=False


def decide(ctx,word,check):
    kind,code,tag,v=fields(word)
    if parity(word)!=check or (word>>8)&511: op,arg="FAULT",0
    elif kind==START and v==0 and code==0:
        ctx.count=ctx.errors=0;ctx.active=True
        op,arg="START",0
    elif kind==SYN: op,arg=decode_syndrome(code,v)
    elif kind==BELL and v<4 and code==0: op,arg=("KEEP","Z","X","XZ")[v],0
    elif kind==SAMPLE and ctx.active and code==0 and v<16:
        # A basis, B basis, A bit, B bit in bits 3..0; only publicly disclosed samples.
        if (v>>3)!=((v>>2)&1): op,arg="DROP",0
        elif ctx.count==MAX: op,arg="FAULT",0
        else:
            ctx.count+=1;ctx.errors+=((v>>1)^v)&1
            op,arg="SIFT",0
    elif kind==FINAL and ctx.active and code==0 and v<16:
        ok=(not ctx.fault and v==15 and ctx.count>=ctx.min_sample
            and ctx.errors*10_000<=ctx.qber_bp*ctx.count)
        ctx.active=False
        op,arg=("RELEASE" if ok else "REJECT"),0
    else: op,arg="FAULT",0
    if op=="FAULT": ctx.fault=True
    return tag,op,arg


class Controller:
    def __init__(self,adaptive=True):
        self.adaptive=adaptive
        self.ctx=Context()
        self.pending=None
        self.response=None
        self.remaining=0
        self.counter_check=0
        self.cfg_ack=False

    def configure(self,offset,value):
        if self.pending is not None or self.response is not None or self.ctx.active:
            return False
        if offset==0 and 0<=value<=10_000: self.ctx.qber_bp=value
        elif offset==4 and 1<=value<=MAX: self.ctx.min_sample=value
        else: return False
        return True

    def read_config(self,offset):
        return {0:self.ctx.qber_bp,4:self.ctx.min_sample,8:self.ctx.count,12:self.ctx.errors,
                16:int(self.ctx.active)|(int(self.ctx.fault)<<1)}.get(offset,0)

    def tick(self,valid=False,word=0,check=0,ready=True,reset=False,cfg=None):
        # Values returned are the pre-edge interface. Reset suppresses both transfers.
        if reset:
            self.__init__(self.adaptive)
            return False,None,False
        check_now=parity(self.ctx.count)^parity(self.ctx.errors)
        if check_now!=self.counter_check: self.ctx.fault=True
        self.cfg_ack=cfg is not None and self.configure(*cfg)
        in_ready=self.pending is None and self.response is None and not self.cfg_ack
        output=self.response
        if output is not None and ready: self.response=None
        if self.pending is not None:
            self.remaining-=1
            if not self.remaining:
                self.response=decide(self.ctx,*self.pending)
                self.pending=None
                self.counter_check=parity(self.ctx.count)^parity(self.ctx.errors)
        if valid and in_ready:
            self.pending=word,check
            kind,_,_,v=fields(word)
            short=kind!=SYN or v==0
            self.remaining=1 if self.adaptive and short else 3
        return in_ready,output,bool(output is not None and ready)


def replay(events,adaptive,stall=True):
    ctrl=Controller(adaptive)
    ctrl.tick(reset=True)
    sent=0;rows=[];responses=[];cycles=0
    while sent<len(events) or ctrl.pending is not None or ctrl.response is not None:
        valid=sent<len(events)
        w,p=events[sent] if valid else (0,0)
        ready=not stall or cycles%7!=3
        in_ready,out,done=ctrl.tick(valid,w,p,ready)
        rows.append(dict(cycle=cycles,in_valid=int(valid),word=w,parity=p,in_ready=int(in_ready),
                         out_ready=int(ready),cmd_valid=int(out is not None),tag=out[0] if out else 0,
                         cmd=out[1] if out else "KEEP",arg=out[2] if out else 0,done=int(done)))
        if valid and in_ready: sent+=1
        if done: responses.append(out)
        cycles+=1
    return rows,responses,ctrl.ctx
