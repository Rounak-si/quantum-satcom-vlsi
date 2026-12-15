OPENQASM 3.0;
include "stdgates.inc";
bit[2] syn;
bit[2] syn1;
bit[2] syn2;
qubit[4] q;
ry(0) q[0];
rz(0) q[0];
cx q[0], q[1];
cx q[0], q[2];
reset q[3];
cx q[0], q[3];
cx q[1], q[3];
x q[3];
syn[0] = measure q[3];
reset q[3];
cx q[1], q[3];
cx q[2], q[3];
syn[1] = measure q[3];
reset q[3];
cx q[0], q[3];
cx q[1], q[3];
syn1[0] = measure q[3];
reset q[3];
cx q[1], q[3];
cx q[2], q[3];
syn1[1] = measure q[3];
reset q[3];
cx q[0], q[3];
cx q[1], q[3];
syn2[0] = measure q[3];
reset q[3];
cx q[1], q[3];
cx q[2], q[3];
syn2[1] = measure q[3];
if ((syn & syn1 | (syn & syn2 | syn1 & syn2)) == 1) {
  x q[0];
}
if ((syn & syn1 | (syn & syn2 | syn1 & syn2)) == 3) {
  x q[1];
}
if ((syn & syn1 | (syn & syn2 | syn1 & syn2)) == 2) {
  x q[2];
}
cx q[0], q[2];
cx q[0], q[1];
