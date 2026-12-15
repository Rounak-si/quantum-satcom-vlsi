"""Regenerate the v2 report, numerical comparisons and status inventory from this run."""
import csv
import json
from xml.sax.saxutils import escape
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Image,Table,TableStyle,Spacer,PageBreak
from PIL import Image as Raster
from .evidence import ROOT,table


def read(out,name):
    with (out/(name+".csv")).open(encoding="utf-8") as f: return list(csv.DictReader(f))


def run(out):
    cases=read(out,"quantum_recovery"); qkd=read(out,"qkd_sessions");qnoise=read(out,"qec_noise")
    resources=read(out,"quantum_resources");lat=read(out,"controller_comparison")
    bells=read(out,"bell_statistics");frames=read(out,"integrated_frames");net=read(out,"network_fidelity")
    qcfg=json.loads((out/"configuration.json").read_text(encoding="utf-8"))
    anc=read(out,"ancilla_comparison")
    ref=read(out,"repeater")
    flag=read(out,"flag_probe")
    plots=out/"plots";plots.mkdir(exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(10,3.7),layout="constrained")
    for code in ("bit","phase","shor","steane"):
        rows=[r for r in qnoise if r["code"]==code]
        axes[0].plot([100*float(r["cx_depolarizing"]) for r in rows],[float(r["bell_fidelity"]) for r in rows],
                     marker="o",label=code)
    axes[0].set(xlabel="Two-qubit depolarization parameter (%)",ylabel="Decoded Bell fidelity",ylim=(0.5,1.02))
    axes[0].legend(fontsize=8)
    clean=[r for r in qkd if r["attack"]=="none" and r["protocol"]=="bb84"]
    axes[1].bar([r["channel"] for r in clean],[int(r["accepted_bits"]) for r in clean],color="#18758a")
    axes[1].set(ylabel="Accepted demonstration bits / window",xlabel="BB84 channel model")
    for ax in axes: ax.grid(axis="y",alpha=.20)
    for ext in ("png","svg"): fig.savefig(plots/("channel_and_recovery."+ext),dpi=200)
    plt.close(fig)
    def grid(columns,rows): return ("table",(columns,rows))
    def para(s): return ("p",s)
    def H(s): return ("h",s)
    def pct(x):return f"{100*float(x):.2f}%"
    statusrows=[
        ("Historical telemetry","COMPLETE — VERIFIED","131 tracked hashes, archived regression and v1 datasets."),
        ("Hamming and SECDED","COMPLETE — VERIFIED","6,144 classical cases, reversible netlists, Aer sample and inverse checks."),
        ("Four quantum codes","COMPLETE — VERIFIED",f"{len(cases)} supported error/state tests, stabilizers, logical operators and Bell references."),
        ("Ancillas and flag","COMPLETE — LIMITED VERIFICATION","Specified input contracts; one Steane check and a bounded probe-fault model."),
        ("BB84 / E91 / post-processing","COMPLETE — LIMITED VERIFICATION","Protocol simulation, authenticated message interface and educational length policy."),
        ("Satellite channel / repeater","COMPLETE — LIMITED VERIFICATION","Illustrative geometries, memory and source assumptions."),
        ("Teleportation and swapping","COMPLETE — VERIFIED","Dynamic feedforward, conditioned and unconditioned fidelity checks."),
        ("Classical controller","COMPLETE — VERIFIED","Specified cycle semantics, fixed/adaptive reference equivalence, handoff and fault vectors."),
        ("Flight hardware, ASIC PPA, full QKD proof","NOT STARTED","Outside the simulation workstream. Student owns RTL-to-GDSII.")]
    table(out,"module_status",[dict(module=x,status=y,scope=z) for x,y,z in statusrows])
    pages=[
        [H("Design and ASIC Implementation of a Hybrid Quantum–Classical Satellite Communication Security and Error-Correction Platform with Reversible Quantum Processing"),
         para("Technical report | Simulation and ASIC architecture handoff | Edition 2"),
         H("Abstract"),para(f"The existing telemetry detector has been extended with automatic Hamming and SECDED recovery, four quantum error-correcting codes and an event-driven communication controller. Every one of 6,144 four-bit payload/error-mask cases was checked, including behavior beyond the classical guarantees. All {len(cases)} ideal supported quantum recovery cases preserved the intended state to numerical precision. The integrated demonstration uses measured samples to qualify a simulated key and authenticate a corrected telemetry payload. Physical hardware and ASIC measurements are subsequent work."),
         H("Architecture"),para("The telemetry path encodes a classical word, injects a packet mask, computes the syndrome, corrects supported errors and verifies a payload MAC. The quantum path prepares logical states or optical symbols, applies the selected channel, measures syndromes or bases and returns events. A classical controller dispatches recovery, accumulates sampled errors and releases a key only after authenticated host decisions. Networking experiments supply Bell outcomes to the same command vocabulary."),
         H("Preserved evidence"),para("The v1 commit 9b0d340 contains 8,704 detection vectors. All 131 tracked files were hashed. An isolated restore passed the historical audit and all 13 regression cases. Current source, datasets, netlists and the original 25 figure pairs remain available at their original paths. New evidence is contained under hybrid/.")],
        [H("Correction and reversibility"),para("The SECDED word appends overall even parity to ABCD p1 p2 p4. Nonzero Hamming address with odd overall parity selects one correction. Nonzero address with even parity signals an uncorrectable word. The reversible circuit retains the input, syndrome, decoded mask and corrected payload. It uncomputes temporary conjunctions. Hamming alone can miscorrect higher-weight errors."),
         grid(["Code","Logical states/cases","Min. ideal fidelity"],[[c,sum(r["code"]==c for r in cases),f"{min(float(r['fidelity']) for r in cases if r['code']==c):.9f}"] for c in ("bit","phase","shor","steane")]),
         para("The Bell reference tests whether recovery preserves amplitudes and relative phase when the logical qubit is entangled with an external system. The bit/phase repetition codes target X/Z faults respectively. Shor and Steane target all single-qubit Paulis. Tests include all six Pauli eigenstates and seeded Haar-distributed pure inputs. Extraction uses reset, measurement and classical feedback; the unitary encoder and the compute-copy-uncompute blocks admit separate inverse checks."),
         H("Fault envelope"),para(f"The selected flag experiment checked {len(flag)} clean/fault locations around a single Steane X stabilizer. Every enumerated probe X fault that produced effective weight two raised the flag. The experiment supplies no full fault-tolerant recovery protocol. Repeated readout masks one deliberately toggled measurement in an ideal three-round majority. Post-recovery syndrome and decoded Bell fidelity are both recorded because residual physical errors can leave the decoded logical state intact.")],
        [H("Resource and noise comparisons"),
         grid(["Steane / graph","Wires","Logical depth","Routed CX","Routed depth"],[[r["circuit"]+" / "+r["graph"],r["circuit_qubits"],r["logical_depth"],r["routed_cx"],r["routed_depth"]] for r in resources if r["circuit"] in ("steane_reused","steane_separate")]),
         para("One reusable probe minimizes this implementation's extraction wires. Six separate probes allow independent operations to overlap. The two columns of routing results use a fixed initial layout and a common basis. They count static operation sites in conditional circuits. A decoded branch executes only its matching recovery."),
         grid(["AND3 design","Wires","CX sites","Correct / 2048 at lambda=.01"],[[r["design"],r["qubits"],r["cx"],r["joint_correct"]] for r in anc if r["noise_lambda"]=="0.01"]),
         para("Direct, clean-work and borrowed-work circuits implement the same XOR into a target. The borrowed implementation accepts a dirty wire. No scratch is sufficient in the comparator gate library with decomposed multi-control gates. This finite comparison establishes no global routed-depth optimum."),
         ("img",("plots/channel_and_recovery.png","Measured logical fidelity and simulated BB84 output across conditions.")),
         para("Independent data X flips give repetition-code Bell infidelity 3p²−2p³ versus p for one bare qubit with ideal recovery. The gate-noise sweep instead inserts depolarization after each CX, including reference preparation when applicable. These models answer different questions.")],
        [H("Satellite link and quantum protocols"),
         grid(["Protocol / link","Clicks","Sifted","Sample QBER","Output bits","Decision"],
              [[r["protocol"]+" / "+r["channel"],r["clicks"],r["sifted"],pct(r["qber"]) if r["qber"] else "—",r["accepted_bits"],r["reason"]]
               for r in qkd if r["attack"]=="none"]),
         para("Each scenario is an illustrative window with single-photon emissions, Gaussian diffraction, pointing jitter, atmospheric attenuation, efficiency and gated background counts. Coincident background clicks randomize the recorded outcome. The E91 local arm has efficiency 0.8. Finite detected events govern the visibility witness and key estimate."),
         H("Noise versus interception"),
         grid(["Clear scenario","Sample QBER","CHSH S","Lower bound","Output bits"],[
             [r["protocol"]+" / "+r["attack"],pct(r["qber"]),next((f"{float(b['chsh']):.3f}" for b in bells if b["channel"]=="clear" and b["attack"]==r["attack"]),"") if r["protocol"]=="e91" else "—",
             next((f"{float(b['chsh_lower']):.3f}" for b in bells if b["channel"]=="clear" and b["attack"]==r["attack"]),"") if r["protocol"]=="e91" else "—",r["accepted_bits"]]
             for r in qkd if r["channel"]=="clear" and r["attack"] in ("none","intercept")]),
         para("A deliberately rotated ordinary channel can produce a sample QBER near the intercept/resend value. A block-level statistic cannot identify an adversary by itself. The sifted sample, public bisection leakage, verification tag and simulated privacy compression are reported separately. The educational release rule is not a composable-security proof.")],
        [H("Networking and event integration"),
         para(f"Teleportation and entanglement swapping completed {len(net)} feedforward conditions. Without the two classical measurement bits a receiver averages over Pauli-related branches. Correcting the selected branch recovers a pure or reference-entangled state. The uncorrected Bell overlap approaches one quarter. This explicitly models the classical-channel dependency."),
         grid(["Memory T (s)","Link success","Pairs / s","Conditional fidelity"],[[r["memory_T_s"],r["link_success"],f"{float(r['pairs_per_s']):.2f}",f"{float(r['fidelity_on_success']):.3f}"] for r in ref if r["link_success"]=="0.05"]),
         para("The repeater model waits for two geometric heralds, degrades the first Werner pair in memory, attempts a 50% Bell measurement and charges feedback time. It is a separate two-link feasibility experiment."),
         grid(["Controller policy","Identical events","Cycles","Cycles / event"],[[r["mode"],r["events"],r["cycles"],f"{float(r['mean_cycles_per_event']):.3f}"] for r in lat]),
         para("The adaptive cycle model takes a short path on zero syndrome or nonsyndrome events. Backpressure and all command decisions are identical for the reference stream. Clock rate, cell area and switching power require the student's implementation. The frame demonstration exercised clean, single, double and triple corruption. Only the clean and single cases were released after status and MAC checks."),
         H("Research interpretation"),para("Reproducible syndrome-to-command and cost comparisons are the contribution. Established codes, BB84, E91, teleportation and swapping provide baselines. Measurements apply to the specified simulator, gate library and workloads. Quantum advantage, flight qualification and CMOS energy savings are unestablished.")],
        [H("Handoff and independent reproduction"),para("From the repository root, run python run_hybrid.py --profile standard. For offline installation use the archived Windows wheels and the locked versions in requirements-lock.txt. The profile also supports fast and extended sample counts. Every test, circuit check and artifact audit must succeed before completion is reported."),
         grid(["Deliverable","Location"],[["RTL ports, Boolean equations, state and timing","hybrid/HARDWARE_HANDOFF.md"],["Stabilizers, measurement order and recovery","hybrid/MATHEMATICS.md; syndrome_rom.csv"],["Gate schedules and figures","gate_schedules.csv; circuits/*.qpy, *.qasm, *.png, *.svg"],["Actual QKD and fault outcomes","qkd_sessions.csv; fault_injection.csv; qec_noise.csv"],["Historical SHA-256 and regression","hybrid/baseline_manifest.json; baseline_regression.txt"],["Offline audit and final backup","hybrid/RELEASE.md; hybrid/offline_verification.json"],["Primary literature and comparison","hybrid/RESEARCH.md"]]),
         H("Acceptance scope"),para("Controlled recovery fidelity and Boolean endpoint comparisons are verified under their specified assumptions. QKD security and satellite-link feasibility have limited verification. The register/handshake behavior is a software reference and synthesizable specification. A physical chip, certified QKD stack and practical fault-tolerant repeater are outside the completed experiments."),
         para("The detailed module status table is saved as module_status.csv. Simulation parameters, per-stage wall times, dependency versions and measured CSV hashes accompany the report.")]]
    md=[];flow=[]
    styles={k:ParagraphStyle(k,fontName="Helvetica-Bold" if k=="h" else "Helvetica",
        fontSize=15 if k=="h" else 10,leading=19 if k=="h" else 14,spaceBefore=6,spaceAfter=7,
        textColor=colors.HexColor("#15485a" if k=="h" else "#263b44")) for k in ("h","p")}
    cell=ParagraphStyle("cell",fontSize=8.1,leading=10.1,fontName="Helvetica")
    for idx,page in enumerate(pages):
        if idx: flow.append(PageBreak())
        for kind,obj in page:
            if kind in styles:
                md.append(("# " if idx==0 and not md else "## ") +obj if kind=="h" else obj)
                flow.append(Paragraph(escape(obj),styles[kind]))
            elif kind=="table":
                header,rows=obj
                md.append("\n".join("| "+" | ".join(map(str,r))+" |" for r in [header,["---"]*len(header),*rows]))
                cells=[[Paragraph(escape(str(v)),cell) for v in r] for r in [header,*rows]]
                t=Table(cells,colWidths=[500/len(header)]*len(header),repeatRows=1,hAlign="LEFT")
                t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#bbdce0")),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf4f5")]),
                    ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),4)]))
                flow.extend([t,Spacer(1,7)])
            else:
                rel,caption=obj
                with Raster.open(out/rel) as im: w,h=im.size
                flow.extend([Image(str(out/rel),width=475,height=475*h/w),Paragraph(caption,cell)])
                md.append(f"![{caption}]({rel})")
    (out/"technical_report.md").write_text("\n\n".join(md)+"\n",encoding="utf-8")
    doc=SimpleDocTemplate(str(out/"technical_report.pdf"),pagesize=A4,topMargin=45,bottomMargin=43,
                          leftMargin=43,rightMargin=43,title="Hybrid quantum-classical telemetry research platform")
    def footer(canvas,document):
        canvas.setFont("Helvetica",8);canvas.setFillColor(colors.HexColor("#226176"))
        canvas.drawString(43,22,"HYBRID TELEMETRY LAB    /    LOCAL SIMULATION    /    "+qcfg["profile"].upper())
        canvas.drawRightString(550,22,str(document.page))
    doc.build(flow,onFirstPage=footer,onLaterPages=footer)
