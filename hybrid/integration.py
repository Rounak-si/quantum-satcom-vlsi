"""Traceable research frame: authenticated QKD control, corrected telemetry, Bell feedforward."""
import hashlib
from . import controller as ctl
from .classical import decode
from .channel import Link
from .protocols import session
from .security import authenticate, authenticated
from .network import swap
from .evidence import IDEAL,SEED,require,table,record
from src.reference import encode


def run(out):
    # Reproducible demonstration credentials; no operational secret or private key material exported.
    bootstrap=hashlib.sha256(b"hybrid offline lab bootstrap").digest()
    header=b"hybrid-v2|session=1|BB84|clear|single-photon"
    tag=authenticate(bootstrap,header)
    auth_ok=authenticated(bootstrap,header,tag)
    require(auth_ok and not authenticated(bootstrap,header+b"!",tag),"HMAC boundary")
    trace=[];keys=[]
    metrics,_=session("bb84",Link(),"none",SEED,trace=trace,key_sink=keys,auth_ok=auth_ok)
    require(len(keys)==1 and keys[0][0]>=256,"usable demonstration block")
    events=[]
    def emit(kind,code,value):
        word=ctl.pack(kind,code,len(events)%256,value)
        events.append((word,ctl.parity(word)))
    emit(ctl.START,0,0)
    for a,b in trace: emit(ctl.SAMPLE,0,(int(a)<<1)|int(b))
    # BB84 has no CHSH prerequisite. Public-message failures abort the host session.
    witness_ok = metrics["protocol"] == "bb84"
    final_flags = (int(auth_ok) << 3 | int(witness_ok) << 2
                   | int(metrics["agreement"]) << 1 | int(metrics["accepted_bits"] > 0))
    final_index = len(events)
    emit(ctl.FINAL,0,final_flags)
    outcomes=IDEAL.run(swap(save=False),shots=8,memory=True,seed_simulator=SEED).result().get_memory()
    for raw in outcomes: emit(ctl.BELL,0,int(raw,2))
    data="1011"
    word=encode("hamming74",data)
    packet=word+str(word.count("1")%2)
    packets=[]
    frame_header=b"telemetry-v2|seq=7|"
    for err in ("00000000","00100000","11000000","11100000"):
        received=format(int(packet,2)^int(err,2),"08b")
        syn,mask,recovered,status=decode(received)
        emit(ctl.SYN,5,int(syn[::-1],2))
        packets.append(dict(data=data,tx=packet,mask=err,rx=received,syndrome=syn,status=status,
                            payload=recovered))
    cycles,commands,ctx=ctl.replay(events,True,False)
    def deliver_frames(command):
        delivered=[]
        released=command=="RELEASE"
        mac=authenticate(keys[0][1][:32],frame_header+data.encode()) if released else None
        for packet in packets:
            mac_ok=released and authenticated(keys[0][2][:32],frame_header+packet["payload"].encode(),mac)
            delivered.append(dict(**packet,mac_ok=mac_ok,deliver=mac_ok and packet["status"]!="uncorrectable"))
        return delivered
    key_release=commands[final_index][1]=="RELEASE"
    require(key_release,"controller blocked verified key")
    # Replay the identical authenticated sample with the host authentication flag cleared.
    rejected_events=events[:final_index]
    rejected_final=ctl.pack(ctl.FINAL,0,final_index%256,final_flags & 7)
    rejected_events.append((rejected_final,ctl.parity(rejected_final)))
    _,rejected_commands,_=ctl.replay(rejected_events,True,False)
    rejected_command=rejected_commands[-1][1]
    rejected_deliveries=sum(p["deliver"] for p in deliver_frames(rejected_command))
    require(rejected_command=="REJECT" and rejected_deliveries==0,"rejected session released telemetry")
    delivered_packets=deliver_frames(commands[final_index][1])
    bell_commands=[v[1] for v in commands[final_index+1:final_index+1+len(outcomes)]]
    require(bell_commands==[("KEEP","Z","X","XZ")[int(raw,2)] for raw in outcomes],"Bell command mapping")
    require([p["deliver"] for p in delivered_packets]==[True,True,False,False],"frame integrity")
    require(ctx.count==metrics["sample"] and ctx.errors==metrics["errors"],"sample transfer")
    table(out,"integrated_frames",delivered_packets)
    record(out,"integrated_session",dict(sample_counter=ctx.count,error_counter=ctx.errors,
        key_bits=metrics["accepted_bits"],events=len(events),classical_cycles=len(cycles),
        bell_outcomes=outcomes,bell_commands=bell_commands,final_flags=final_flags,
        authentication_failure_command=rejected_command,authentication_failure_deliveries=rejected_deliveries,
        mac="HMAC-SHA-256; simulated authentication and payload integrity",
        key_release=key_release,key_material_exported=False))
