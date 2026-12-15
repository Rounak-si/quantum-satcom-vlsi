OPENQASM 3.0;
include "stdgates.inc";
bit[2] c;
qubit[4] q;
h q[0];
cx q[0], q[1];
h q[2];
cx q[2], q[3];
cx q[1], q[2];
h q[1];
c[0] = measure q[1];
c[1] = measure q[2];
if (c[1]) {
  x q[3];
}
if (c[0]) {
  z q[3];
}
