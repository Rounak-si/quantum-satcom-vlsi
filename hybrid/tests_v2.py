from pathlib import Path
import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator,Statevector,Pauli,Clifford
from . import qec,controller as ctl
from .channel import Link
from .security import toeplitz,authenticate,authenticated,process
from .classical import decode
from .evidence import SEED


@pytest.mark.parametrize("code",qec.WIDTH)
def test_code_space_and_logical_operators(code):
    enc=qec.encoder(code)
    assert Clifford(enc.compose(enc.inverse())) == Clifford(QuantumCircuit(enc.num_qubits))
    zero=Statevector.from_instruction(enc)
    prep=QuantumCircuit(enc.num_qubits);prep.x(0);prep.compose(enc,inplace=True)
    one=Statevector.from_instruction(prep)
    def pauli(axis,row):
        return Pauli("".join(axis if i in row else "I" for i in reversed(range(enc.num_qubits))))
    for axis,row in qec.checks(code):
        for state in (zero,one): assert np.isclose(state.expectation_value(pauli(axis,row)),1)
    lx,lz={"bit":(("X",range(3)),("Z",[0])),"phase":(("Z",range(3)),("X",[0])),
           "steane":(("X",range(7)),("Z",range(7))),"shor":(("Z",[0,3,6]),("X",range(3)))}[code]
    assert zero.evolve(pauli(*lx)).equiv(one)
    assert np.isclose(one.expectation_value(pauli(*lz)),-1)
    assert np.isclose(zero.expectation_value(pauli(*lz)),1)


def test_toeplitz_direct():
    rng=np.random.default_rng(SEED)
    for n,l in ((1,1),(25,16),(78,65)):
        a=rng.integers(0,2,n,dtype=np.uint8);s=rng.integers(0,2,n+l-1,dtype=np.uint8)
        direct=[sum(int(s[n-1+i-j])*int(a[j]) for j in range(n))%2 for i in range(l)]
        assert np.array_equal(toeplitz(a,s,l),direct)


def test_authentication():
    tag=authenticate(b"research-only",b"session 1")
    assert authenticated(b"research-only",b"session 1",tag)
    assert not authenticated(b"research-only",b"session 2",tag)
    a=np.zeros(500,dtype=np.uint8)
    assert process(a,a,np.random.default_rng(0),auth_ok=False)["reason"]=="authentication"


def test_readout_backpressure_and_reset():
    c=ctl.Controller()
    w=ctl.pack(ctl.BELL,0,9,3)
    assert c.tick(True,w,ctl.parity(w))[0]
    c.tick()
    for _ in range(3):
        ready,cmd,done=c.tick(ready=False)
        assert (ready,cmd,done)==(False,(9,"XZ",0),False)
    assert c.tick(reset=True)==(False,None,False)
    assert c.tick()==(True,None,False)


def test_saturation_and_reserved_fields():
    ctx=ctl.Context(count=ctl.MAX,active=True)
    w=ctl.pack(ctl.SAMPLE,0,11,0)
    assert ctl.decide(ctx,w,ctl.parity(w))[1]=="FAULT"
    w=ctl.pack(ctl.SYN,0,0,0)|256
    assert ctl.decide(ctl.Context(),w,ctl.parity(w))[1]=="FAULT"


def test_closed_window():
    assert Link(available=False).detections(np.random.default_rng(1),"bb84")[1:3]==(0,0)
    with pytest.raises(ValueError): Link(range_km=-1).probabilities()


def test_secded_p_bit():
    assert decode("00000001")==("0001","00000001","0000","applied")

def test_configuration_and_latched_fault():
    c=ctl.Controller()
    assert c.configure(0,800) and c.configure(4,90)
    assert not c.configure(0,10001) and not c.configure(4,0)
    w=ctl.pack(ctl.START,0,7,0)
    c.tick(True,w,ctl.parity(w))
    assert not c.configure(0,500)
    c.tick();c.tick()
    assert c.ctx.active and not c.configure(4,12)
    c.tick(reset=True)
    assert c.ctx.qber_bp==1100 and c.ctx.min_sample==128

def test_wire_order_and_classical_command():
    for pos in range(8):
        word=''.join('1' if q==pos else '0' for q in range(8))
        s,mask,_,_=decode(word)
        assert ctl.decode_syndrome(5,int(s[::-1],2))==('APPLIED',pos)

def test_qkd_sample_edge():
    rng=np.random.default_rng(31);a=np.zeros(255,dtype=np.uint8)
    assert process(a,a,rng)['reason']=='insufficient_sift'
    a=np.zeros(2048,dtype=np.uint8)
    assert process(a,1-a,rng)['reason']=='qber'
    assert process(a,a,rng,witness=False)['reason']=='bell_test'


def test_config_priority():
    c=ctl.Controller(); w=ctl.pack(ctl.START,0,0,0)
    assert not c.tick(True,w,ctl.parity(w),cfg=(0,750))[0]
    assert c.cfg_ack and c.read_config(0)==750
    assert c.tick(True,w,ctl.parity(w),cfg=(0,10001))[0]
    assert not c.cfg_ack and c.read_config(0xff)==0


def test_authenticated_public_replay():
    from .security import Discussion
    d=Discussion(b'known-test-key',b'session1')
    tag=authenticate(d.secret,d.frame('sample',b'0101'))
    assert not d.accept('sample',b'0100',tag)
    assert d.accept('sample',b'0101',tag)
    assert not d.accept('sample',b'0101',tag)
