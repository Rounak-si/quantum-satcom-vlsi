"""Flag one weight-four Steane X stabilizer against a single X on its probe."""
from qiskit import QuantumCircuit
from .qec import encoder
from .evidence import IDEAL,SEED,table,require

ROW=(0,2,4,6)
SEQUENCE=(0,"flag",2,4,"flag",6)


def probe(gap=None):
    qc=QuantumCircuit(9,2,name="Steane_flag_probe")
    qc.compose(encoder("steane"),range(7),inplace=True)
    qc.h(7)
    for i,item in enumerate(SEQUENCE):
        if gap==i: qc.x(7)
        qc.cx(7,8 if item=="flag" else item)
    if gap==len(SEQUENCE): qc.x(7)
    qc.h(7);qc.measure(7,0);qc.measure(8,1)
    return qc


def run(out):
    rows=[]
    for gap in [None,*range(len(SEQUENCE)+1)]:
        suffix=() if gap is None else SEQUENCE[gap:]
        raw=sum(isinstance(i,int) for i in suffix)
        effective=min(raw,4-raw)
        predicted=suffix.count("flag")%2
        res=IDEAL.run(probe(gap),shots=8,seed_simulator=SEED).result().get_counts()
        require(all(int(key[0])==predicted for key in res),res)
        require(effective<2 or predicted==1,gap)
        rows.append(dict(gap="clean" if gap is None else gap,data_weight=raw,
                         weight_mod_measured_stabilizer=effective,predicted_flag=predicted,
                         observed=str(dict(res))))
    table(out,"flag_probe",rows)
