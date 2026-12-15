"""Reproducible educational post-processing; public seeds and external auth boundary."""
import hashlib
import hmac
from math import ceil,log,log2,sqrt
import numpy as np
from scipy.signal import fftconvolve

EPS=1e-6
TAG=64


def toeplitz(x,seed,nout):
    if len(seed)!=len(x)+nout-1 or nout<1 or len(x)<1:
        raise ValueError("invalid Toeplitz dimensions")
    coeff=fftconvolve(x.astype(float),seed.astype(float))
    return (np.rint(coeff[len(x)-1:len(x)-1+nout]).astype(np.int64)%2).astype(np.uint8)


def authenticate(secret,transcript):
    return hmac.digest(secret,transcript,"sha256")


def authenticated(secret,transcript,tag):
    return hmac.compare_digest(authenticate(secret,transcript),tag)


class Discussion:
    """In-memory authenticated public messages bound to one session and sequence."""
    def __init__(self,secret,session_id):
        self.secret=secret
        self.session_id=session_id
        self.next_seq=0
        self.public_bytes=0

    def frame(self,label,payload):
        return self.session_id+bytes(1)+self.next_seq.to_bytes(8,"big")+label.encode("ascii")+bytes(1)+payload

    def accept(self,label,payload,tag):
        if not authenticated(self.secret,self.frame(label,payload),tag):
            return False
        self.next_seq+=1
        self.public_bytes+=len(payload)+len(tag)
        return True

    def publish(self,label,payload):
        tag=authenticate(self.secret,self.frame(label,payload))
        if not self.accept(label,payload,tag):
            raise ValueError("public-message authentication failed")


def reconcile(a,b,rng):
    """Both disclosed parities are charged, including at each bisection."""
    bob=b.copy()
    leak=0
    transcript=bytearray()
    for width in (12,24,48,96,192,384,768,1536):
        perm=rng.permutation(len(a))
        for start in range(0,len(a),width):
            idx=perm[start:start+width]
            def mismatch(index):
                nonlocal leak
                av=int(a[index].sum())%2
                bv=int(bob[index].sum())%2
                transcript.append(2*av+bv)
                leak+=2
                return av!=bv
            if mismatch(idx):
                while len(idx)>1:
                    mid=len(idx)//2
                    idx=idx[:mid] if mismatch(idx[:mid]) else idx[mid:]
                bob[idx[0]]^=1
    return bob,leak,bytes(transcript)


def process(alice,bob,rng,*,witness=True,auth_ok=True,trace=None,key_sink=None,discussion=None):
    n=len(alice)
    if n!=len(bob): raise ValueError("endpoint lengths differ")
    result=dict(sifted=n,sample=0,errors=0,qber=None,q_upper=None,leak_ec=0,verify_bits=0,
                remaining=0,proposed_bits=0,accepted_bits=0,reason="insufficient_sift",
                key_digest="",agreement=False)
    if not auth_ok:
        result["reason"]="authentication"; return result
    if n<256: return result
    order=rng.permutation(n)
    m=max(128,n//4)
    test,keep=order[:m],order[m:]
    k=len(keep)
    if trace is not None:
        trace.extend(zip(alice[test].tolist(),bob[test].tolist()))
    if discussion:
        discussion.publish("sample",test.astype("<u4").tobytes()+alice[test].tobytes()+bob[test].tobytes())
    err=int(np.count_nonzero(alice[test]!=bob[test]))
    q=err/m
    # Serfling random-sample bound on remaining same-basis bit errors.
    upper=min(1.,q+sqrt(n*(k+1)*log(1/EPS)/(2*m*k*k)))
    result.update(sample=m,errors=err,qber=q,q_upper=upper,remaining=k)
    if not witness: result["reason"]="bell_test"; return result
    if q>.11 or upper>=.5: result["reason"]="qber"; return result
    a=alice[keep]
    corrected,leak,transcript=reconcile(a,bob[keep],rng)
    if discussion: discussion.publish("reconciliation",transcript)
    tag_seed=rng.integers(0,2,k+TAG-1,dtype=np.uint8)
    alice_tag=toeplitz(a,tag_seed,TAG)
    if discussion: discussion.publish("verification",tag_seed.tobytes()+alice_tag.tobytes())
    verify=bool(np.array_equal(alice_tag,toeplitz(corrected,tag_seed,TAG)))
    result.update(leak_ec=leak,verify_bits=TAG)
    if not verify: result["reason"]="verification"; return result
    entropy=0 if upper==0 else -upper*log2(upper)-(1-upper)*log2(1-upper)
    length=max(0,int(k*(1-entropy))-leak-TAG-ceil(2*log2(1/EPS)))
    result["proposed_bits"]=length
    if length==0: result["reason"]="budget"; return result
    seed=rng.integers(0,2,k+length-1,dtype=np.uint8)
    if discussion: discussion.publish("privacy",seed.tobytes())
    key=toeplitz(a,seed,length)
    bob_key=toeplitz(corrected,seed,length)
    agreement=bool(np.array_equal(key,bob_key))
    if not agreement: raise AssertionError("verification-tag collision in simulation")
    if key_sink is not None: key_sink.append((length,np.packbits(key).tobytes(),np.packbits(bob_key).tobytes()))
    result.update(accepted_bits=length,reason="accepted",agreement=True,
                  key_digest=hashlib.sha256(np.packbits(key).tobytes()).hexdigest())
    return result
