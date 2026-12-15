OPENQASM 3.0;
include "stdgates.inc";
bit[2] syn;
qubit[4] q;
ry(pi/3) q[0];
rz(0.37) q[0];
cx q[0], q[1];
cx q[0], q[2];
x q[0];
reset q[3];
cx q[0], q[3];
cx q[1], q[3];
syn[0] = measure q[3];
reset q[3];
cx q[1], q[3];
cx q[2], q[3];
syn[1] = measure q[3];
if (syn == 1) {
  x q[0];
}
if (syn == 3) {
  x q[1];
}
if (syn == 2) {
  x q[2];
}
cx q[0], q[2];
cx q[0], q[1];
