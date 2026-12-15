OPENQASM 3.0;
include "stdgates.inc";
bit[2] c;
qubit[1] q;
x q[0];
h q[0];
h q[0];
c[1] = measure q[0];
