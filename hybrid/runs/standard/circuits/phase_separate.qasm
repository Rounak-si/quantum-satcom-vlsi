OPENQASM 3.0;
include "stdgates.inc";
bit[2] syn;
qubit[5] q;
ry(pi/3) q[0];
rz(0.37) q[0];
cx q[0], q[1];
cx q[0], q[2];
h q[0];
h q[1];
h q[2];
z q[0];
reset q[3];
h q[3];
cx q[3], q[0];
cx q[3], q[1];
h q[3];
syn[0] = measure q[3];
reset q[4];
h q[4];
cx q[4], q[1];
cx q[4], q[2];
h q[4];
syn[1] = measure q[4];
if (syn == 1) {
  z q[0];
}
if (syn == 3) {
  z q[1];
}
if (syn == 2) {
  z q[2];
}
h q[2];
h q[1];
h q[0];
cx q[0], q[2];
cx q[0], q[1];
