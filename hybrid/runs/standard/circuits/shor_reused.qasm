OPENQASM 3.0;
include "stdgates.inc";
bit[8] syn;
qubit[10] q;
ry(pi/3) q[0];
rz(0.37) q[0];
cx q[0], q[3];
cx q[0], q[6];
h q[0];
cx q[0], q[1];
cx q[0], q[2];
h q[3];
cx q[3], q[4];
cx q[3], q[5];
h q[6];
cx q[6], q[7];
cx q[6], q[8];
x q[0];
reset q[9];
cx q[0], q[9];
cx q[1], q[9];
syn[0] = measure q[9];
reset q[9];
cx q[1], q[9];
cx q[2], q[9];
syn[1] = measure q[9];
reset q[9];
cx q[3], q[9];
cx q[4], q[9];
syn[2] = measure q[9];
reset q[9];
cx q[4], q[9];
cx q[5], q[9];
syn[3] = measure q[9];
reset q[9];
cx q[6], q[9];
cx q[7], q[9];
syn[4] = measure q[9];
reset q[9];
cx q[7], q[9];
cx q[8], q[9];
syn[5] = measure q[9];
reset q[9];
h q[9];
cx q[9], q[0];
cx q[9], q[1];
cx q[9], q[2];
cx q[9], q[3];
cx q[9], q[4];
cx q[9], q[5];
h q[9];
syn[6] = measure q[9];
reset q[9];
h q[9];
cx q[9], q[3];
cx q[9], q[4];
cx q[9], q[5];
cx q[9], q[6];
cx q[9], q[7];
cx q[9], q[8];
h q[9];
syn[7] = measure q[9];
if (syn == 1) {
  x q[0];
}
if (syn == 3) {
  x q[1];
}
if (syn == 2) {
  x q[2];
}
if (syn == 4) {
  x q[3];
}
if (syn == 12) {
  x q[4];
}
if (syn == 8) {
  x q[5];
}
if (syn == 16) {
  x q[6];
}
if (syn == 48) {
  x q[7];
}
if (syn == 32) {
  x q[8];
}
if (syn == 65) {
  y q[0];
}
if (syn == 67) {
  y q[1];
}
if (syn == 66) {
  y q[2];
}
if (syn == 196) {
  y q[3];
}
if (syn == 204) {
  y q[4];
}
if (syn == 200) {
  y q[5];
}
if (syn == 144) {
  y q[6];
}
if (syn == 176) {
  y q[7];
}
if (syn == 160) {
  y q[8];
}
if (syn == 64) {
  z q[0];
}
if (syn == 192) {
  z q[3];
}
if (syn == 128) {
  z q[6];
}
cx q[6], q[8];
cx q[6], q[7];
h q[6];
cx q[3], q[5];
cx q[3], q[4];
h q[3];
cx q[0], q[2];
cx q[0], q[1];
h q[0];
cx q[0], q[6];
cx q[0], q[3];
