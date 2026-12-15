"""Portable QPY, OpenQASM 3, mapped costs and complete gate/wire schedules."""
import csv
import io
from pathlib import Path
from time import perf_counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit,qpy,qasm3,transpile
from qiskit.converters import circuit_to_dag
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import CouplingMap
from . import classical,gates,qec,network,protocols
from .evidence import SEED,table,record,require,IDEAL


def inventory():
    for name in ("x","y","z","h","cx","cz","ccx","swap","cswap","ch"):
        yield "gate_"+name,gates.gate(name),0,0,"primitive"
    yield "uncompute_and",gates.compute_copy(),0,1,"function"
    for design in ("direct","clean","borrowed"):
        yield "and3_"+design,gates.triple_and(design),0,int(design!="direct"),"function"
    for ext in (False,True):
        stem="secded" if ext else "hamming"
        yield stem+"_encode",classical.encoder(ext),0,0,"boolean"
        yield stem+"_correct",classical.correction(ext),0,1+int(ext),"boolean"
    for code,n in qec.WIDTH.items():
        enc=qec.encoder(code)
        yield code+"_encoder",enc,1,0,"qec"
        yield code+"_decoder",enc.inverse(),1,0,"qec"
        for parallel in (False,True):
            design="separate" if parallel else "reused"
            qc=qec.experiment(code,(np.pi/3,.37),[(qec.errors(code)[0])],parallel=parallel,save=False)
            yield code+"_"+design,qc,1,len(qec.checks(code)) if parallel else 1,"qec"
        m=len(qec.checks(code))
        extract=QuantumCircuit(n+1,m,name=code+"_syndrome")
        for j,(axis,row) in enumerate(qec.checks(code)):
            qec.extract_one(extract,axis,row,n,extract.clbits[j])
        yield code+"_syndrome",extract,1,1,"qec"
    yield "bb84_preparation",protocols.bb_prepare(1,1),1,0,"protocol"
    yield "bb84_transmission",protocols.bb_trial(1,1,1),1,0,"protocol"
    yield "bb84_intercept_example",protocols.bb_trial(1,1,1,0),1,0,"protocol"
    yield "e91_pair",protocols.bell_pair(),0,0,"protocol"
    yield "e91_settings",protocols.e91_trial(0,1),0,0,"protocol"
    yield "teleport_bell_reference",network.teleport(None,save=False),1,0,"network"
    yield "swap_remote_pair",network.swap(save=False),0,0,"network"
    from .flag import probe
    yield "steane_flag_probe",probe(),1,2,"qec"
    yield "bit_repeat_measurement",qec.experiment("bit",(0.,0.),readout_flip=0,rounds=3,save=False),1,1,"qec"


def schedule(circuit):
    rows=[]
    def visit(block,qmap,cmap,path,condition):
        for idx,item in enumerate(block.data):
            op=item.operation
            qs=[qmap[block.find_bit(q).index] for q in item.qubits]
            cs=[cmap[block.find_bit(c).index] for c in item.clbits]
            step=f"{path}{idx+1}"
            if op.name=="if_else":
                cond=op.condition
                if isinstance(cond,tuple):
                    lhs,val=cond
                    if hasattr(lhs,"name"): cond=f"{lhs.name} == {int(val)}"
                    else: cond=f"c[{cmap[block.find_bit(lhs).index]}] == {int(val)}"
                else: cond="bitwise majority of three syndrome registers == "+str(op.condition.right.value)
                for b,sub in enumerate(op.blocks):
                    visit(sub,qs,cs,step+".",str(cond) if b==0 else "else "+str(cond))
            else:
                rows.append(dict(step=step,gate=op.name,qubits=" ".join(map(str,qs)),
                                 cbits=" ".join(map(str,cs)),parameters=" ".join(map(str,op.params)),guard=condition))
    visit(circuit,list(range(circuit.num_qubits)),list(range(circuit.num_clbits)),"","always")
    return rows


def figure(folder,name,circuit,rows):
    # The complete netlist is folded into strips. Conditional gates retain a guard reference.
    span=32
    chunks=[rows[i:i+span] for i in range(0,len(rows),span)] or [[]]
    n=circuit.num_qubits
    fig,axs=plt.subplots(len(chunks),1,squeeze=False,
                         figsize=(max(4,min(16,.48*min(len(rows),span)+1.2)),len(chunks)*(.20*n+.88)+.55))
    for ax,chunk in zip(axs[:,0],chunks):
        ax.set(xlim=(-.8,len(chunk)-.3 if chunk else 1),ylim=(n-.35,-1.05))
        ax.set_yticks(range(n),[f"q{i}" for i in range(n)],fontsize=6)
        ax.set_xticks([]);ax.tick_params(length=0)
        for spine in ax.spines.values(): spine.set_visible(False)
        for i in range(n): ax.axhline(i,c="#b0bec5",lw=.6,zorder=0)
        for x,row in enumerate(chunk):
            q=list(map(int,row["qubits"].split()))
            if not q: continue
            op=row["gate"]
            ax.plot([x,x],[min(q),max(q)],c="#13556e",lw=.9)
            if op in ("cx","ccx","mcx","cz","ch","cswap"):
                count=1 if op=="cswap" else len(q)-1
                ax.scatter([x]*count,q[:count],s=10,c="#164d65")
                targets=q[count:]
            else: targets=q
            for t in targets:
                label={"cx":"⊕","ccx":"⊕","mcx":"⊕","swap":"×","cswap":"×","measure":"M","reset":"0"}.get(op,op.upper())
                if row["guard"]!="always": label+="*"
                ax.text(x,t,label,ha="center",va="center",fontsize=6.5,
                        bbox=dict(boxstyle="round,pad=.10",fc="#e4f1f3",ec="#327086",lw=.5))
        if chunk: ax.set_title("Steps "+chunk[0]["step"]+" to "+chunk[-1]["step"],fontsize=7,loc="left",pad=1)
    fig.suptitle(name.replace("_"," ")+"   |   * classical condition in schedule",fontsize=10)
    fig.tight_layout(rect=[0,0,1,.97])
    for ext in ("png","svg"):
        fig.savefig(folder/(name+"."+ext),dpi=140,bbox_inches="tight")
    plt.close(fig)


def run(out,profile):
    folder=out/"circuits";folder.mkdir(exist_ok=True)
    metrics=[];allrows=[];maps=[];timings=[]
    for name,circuit,logical,scratch,family in inventory():
        started=perf_counter()
        path=folder/(name+".qpy")
        with path.open("wb") as f: qpy.dump(circuit,f)
        with path.open("rb") as f: restored=qpy.load(f)[0]
        require(restored==circuit,"QPY "+name)
        (folder/(name+".qasm")).write_text(qasm3.dumps(circuit),encoding="utf-8")
        rows=schedule(circuit)
        allrows.extend(dict(circuit=name,**r) for r in rows)
        figure(folder,name,circuit,rows)
        maps.append(dict(name=name,family=family,qubits=circuit.num_qubits,
                         qregs=[(r.name,len(r)) for r in circuit.qregs],cregs=[(r.name,len(r)) for r in circuit.cregs]))
        for graph in ("complete","line"):
            n=circuit.num_qubits
            coupling=CouplingMap.from_full(n) if graph=="complete" else CouplingMap.from_line(n)
            backend=GenericBackendV2(n,basis_gates=["x","sx","rz"]+(["cx"] if n>1 else []),coupling_map=coupling,
                                     control_flow=True,noise_info=False,seed=SEED)
            mapped=transpile(circuit,backend=backend,initial_layout=list(range(n)),optimization_level=1,
                             seed_transpiler=SEED,num_processes=1)
            dag=circuit_to_dag(mapped)
            ops=dag.count_ops(recurse=True)
            names=[r["gate"] for r in rows]
            metrics.append(dict(circuit=name,family=family,graph=graph,logical_information_qubits=logical,
                circuit_qubits=n,dedicated_work_or_extraction=scratch,cx=names.count("cx"),ccx=names.count("ccx"),
                h=names.count("h"),measure=names.count("measure"),reset=names.count("reset"),
                gate_sites=sum(s not in ("measure","reset","barrier") for s in names),
                logical_depth=circuit_to_dag(circuit).depth(recurse=True),routed_cx=ops.get("cx",0),
                routed_depth=dag.depth(recurse=True)))
        timings.append(dict(circuit=name,export_and_two_compilations_s=perf_counter()-started))
    table(out,"quantum_resources",metrics);table(out,"gate_schedules",allrows)
    record(out,"wire_registers",maps);record(out,"export_timings",timings)
