"""Generate publication figures from measured data and circuit objects."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd
from src.parity import DESIGNS, parity_block
from src.linear_codes import CRC3, GRID, HAMMING, parity
from src.reversible_gates import primitive
from src.telemetry_system import transmitter,receiver,telemetry
from .common import ROOT,PROCESSED,write_csv

FIG = ROOT/"diagrams"
HW = ROOT/"hardware_handoff"/"circuit_diagrams"
PLOT = ROOT/"results/plots"
COLORS = ["#12647a","#ca681e","#386c39","#84539b"]


def save(fig,path):
    for ext in ("png","svg"):
        fig.savefig(path.with_suffix("."+ext),bbox_inches="tight",dpi=240,facecolor="white")
    plt.close(fig)


def draw(circuit,path):
    fig = circuit.draw(output="mpl",fold=-1,style="bw",scale=.85)
    save(fig,path)


def label_box(ax,x,y,txt,w=.205,h=.29,fill="#eaf4f6"):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle="round,pad=0.007",
                                facecolor=fill,edgecolor="#397389",linewidth=1.2))
    ax.text(x,y,txt,ha="center",va="center",fontsize=10)


def arrow(ax,x1,y1,x2,y2):
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),
                arrowprops=dict(arrowstyle="-|>",color="#315662",lw=1.3,shrinkA=1,shrinkB=1))


def system():
    fig,ax = plt.subplots(figsize=(10.4,2.4))
    ax.set(xlim=(0,1),ylim=(0,1))
    ax.axis("off")
    centers = [.12,.37,.62,.87]
    labels = ["Payload\nW data bits","Transmitter\nappend R checks","Channel\nRX = TX XOR mask","Receiver\nsyndrome + packet"]
    for x,title in zip(centers,labels):
        label_box(ax,x,.52,title)
    for a,b in zip(centers,centers[1:]):
        arrow(ax,a+.11,.52,b-.11,.52)
    ax.text(.62,.14,"Mask belongs to the testbench",ha="center",fontsize=9)
    ax.set_title("Parallel packet path",loc="left",weight="bold",fontsize=14)
    save(fig,HW/"system")


def equations(code,labels):
    # Explicit two-input XOR tree for each check row, with independent source taps.
    height = len(labels)*1.48+.6
    fig,axes = plt.subplots(len(labels),1,figsize=(9,height),squeeze=False)
    for ax,row,label in zip(axes[:,0],code.rows,labels):
        ax.set(xlim=(-.5,8.4),ylim=(-.1,1.1))
        ax.axis("off")
        sources = ["ABCD"[i] for i in row]
        active = [(0,(i+.5)/len(sources),c) for i,c in enumerate(sources)]
        for x,y,c in active:
            ax.text(x,y,c,ha="right",va="center",fontsize=10)
        level = 0
        while len(active)>1:
            level += 1
            new = []
            for i in range(0,len(active)-1,2):
                a,b = active[i:i+2]
                x,y=1.45*level,(a[1]+b[1])/2
                for start in (a,b):
                    arrow(ax,start[0]+.16,start[1],x-.19,y)
                ax.text(x,y,"⊕",ha="center",va="center",fontsize=17)
                new.append((x,y,""))
            active = new + (active[-1:] if len(active)%2 else [])
        x,y,_ = active[0]
        arrow(ax,x+.18,y,4.15,y)
        ax.text(4.2,y,"f = "+label,va="center",fontsize=10)
        ax.text(6.1,.87,"received "+label,fontsize=9,ha="center")
        arrow(ax,6.1,.78,6.1,.55)
        arrow(ax,5.15,y,5.87,.45)
        ax.text(6.1,.45,"⊕",ha="center",va="center",fontsize=17)
        arrow(ax,6.32,.45,7.25,.45)
        ax.text(7.32,.45,"s["+label+"]",va="center",fontsize=10)
    fig.suptitle(f"{code.name}   •   XOR reductions and receiver checks",x=.04,ha="left",weight="bold")
    fig.text(.04,.02,"TX uses f(payload). RX repeats the reduction on received data and adds the received check.",fontsize=9)
    fig.subplots_adjust(top=1-.37/height,bottom=.38/height)
    save(fig,HW/(code.name+"_logic"))


def run():
    system()
    for name in ("x","cx","ccx","cswap"):
        draw(primitive(name),FIG/("gate_"+name))
    for design in DESIGNS:
        draw(parity_block(4,design),FIG/("parity_"+design))
    codes = [(parity(4),["P"]),(CRC3,["r2","r1","r0"]),
             (HAMMING,["p1","p2","p4"]),(GRID,["row0","row1","col0","col1"])]
    schedule = []
    for code,labels in codes:
        equations(code,labels)
        for stage,circuit in (("tx",transmitter(code)),("rx",receiver(code))):
            draw(circuit,FIG/(code.name+"_"+stage))
            for i,item in enumerate(circuit.data):
                a,b = [circuit.find_bit(q).index for q in item.qubits]
                labels_all = list("ABCD")+labels+["s_"+s for s in labels]
                schedule.append(dict(code=code.name,stage=stage,step=i+1,gate=item.operation.name,
                                     control_q=a,target_q=b,control=labels_all[a],target=labels_all[b]))
    write_csv(ROOT/"hardware_handoff/gate_connections.csv",schedule)
    draw(telemetry(parity(4),"1011","00001",capture_tx=False),FIG/"end_to_end")
    df=pd.read_csv(PROCESSED/"parity_resources.csv")
    fig,axes=plt.subplots(1,2,figsize=(10,4.2),layout="constrained")
    for (design,g),color in zip(df[df.topology=="line"].groupby("design"),COLORS):
        for ax,metric in zip(axes,["logical_depth","mapped_two_qubit"]):
            ax.plot(g.width,g[metric],"o-",label=design.replace("_"," "),color=color)
    for ax,title in zip(axes,["Logical depth","Two-qubit gates on a line"]):
        ax.set(xlabel="Payload bits",ylabel=title)
        ax.grid(alpha=.22)
    axes[0].legend(frameon=False,fontsize=8)
    save(fig,PLOT/"scaling")
    df=pd.read_csv(PROCESSED/"coverage.csv")
    fig,ax=plt.subplots(figsize=(8,4),layout="constrained")
    for (code,g),color in zip(df[df.weight>0].groupby("code"),COLORS):
        offset=(list(sorted(df.code.unique())).index(code)-1.5)*.055
        ax.plot(g.weight+offset,100*g.flagged/g.cases,"o-",label=code,color=color)
    ax.set(xlabel="Number of flipped packet bits",ylabel="Corrupted words flagged (%)",
           ylim=(-4,104),xticks=range(1,9))
    ax.legend(frameon=False,ncol=2)
    ax.grid(alpha=.22)
    save(fig,PLOT/"coverage")
    noise=pd.read_csv(ROOT/"results/raw_data/noise.csv",dtype={"mask":str})
    fig,ax=plt.subplots(figsize=(8.2,4),layout="constrained")
    for idx,(mask,g) in enumerate(noise.groupby("mask",sort=True)):
        x=[i+(idx-.5)*.32 for i in range(len(g))]
        lower=(g.fraction-g.ci95_low).clip(lower=0)
        upper=(g.ci95_high-g.fraction).clip(lower=0)
        ax.bar(x,100*g.fraction,.32,label="mask "+mask,color=COLORS[idx],
               yerr=[100*lower,100*upper],capsize=2)
    ax.set_xticks(range(len(g)),[s.replace("x_","").replace("_","\n") for s in g.model],fontsize=8)
    ax.set_ylabel("Wrong syndrome (%) with Wilson 95% interval")
    ax.legend(frameon=False)
    save(fig,PLOT/"noise")


if __name__ == "__main__":
    run()
