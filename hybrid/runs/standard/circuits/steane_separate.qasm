OPENQASM 3.0;
include "stdgates.inc";
bit[6] syn;
qubit[13] q;
ry(pi/3) q[0];
rz(0.37) q[0];
h q[1];
h q[2];
h q[3];
cx q[6], q[5];
cx q[6], q[4];
cx q[6], q[3];
cx q[6], q[2];
cx q[6], q[1];
cx q[5], q[6];
cx q[5], q[3];
cx q[5], q[1];
cx q[5], q[0];
cx q[4], q[6];
cx q[4], q[3];
cx q[4], q[2];
cx q[4], q[0];
swap q[4], q[5];
cx q[3], q[6];
cx q[3], q[5];
cx q[3], q[4];
cx q[2], q[6];
cx q[2], q[3];
cx q[2], q[1];
cx q[2], q[0];
cx q[1], q[5];
cx q[1], q[3];
cx q[1], q[0];
cx q[0], q[6];
cx q[0], q[5];
cx q[0], q[4];
cx q[0], q[3];
cx q[0], q[2];
cx q[0], q[1];
x q[0];
reset q[7];
cx q[0], q[7];
cx q[2], q[7];
cx q[4], q[7];
cx q[6], q[7];
syn[0] = measure q[7];
reset q[8];
cx q[1], q[8];
cx q[2], q[8];
cx q[5], q[8];
cx q[6], q[8];
syn[1] = measure q[8];
reset q[9];
cx q[3], q[9];
cx q[4], q[9];
cx q[5], q[9];
cx q[6], q[9];
syn[2] = measure q[9];
reset q[10];
h q[10];
cx q[10], q[0];
cx q[10], q[2];
cx q[10], q[4];
cx q[10], q[6];
h q[10];
syn[3] = measure q[10];
reset q[11];
h q[11];
cx q[11], q[1];
cx q[11], q[2];
cx q[11], q[5];
cx q[11], q[6];
h q[11];
syn[4] = measure q[11];
reset q[12];
h q[12];
cx q[12], q[3];
cx q[12], q[4];
cx q[12], q[5];
cx q[12], q[6];
h q[12];
syn[5] = measure q[12];
if (syn == 1) {
  x q[0];
}
if (syn == 2) {
  x q[1];
}
if (syn == 3) {
  x q[2];
}
if (syn == 4) {
  x q[3];
}
if (syn == 5) {
  x q[4];
}
if (syn == 6) {
  x q[5];
}
if (syn == 7) {
  x q[6];
}
if (syn == 9) {
  y q[0];
}
if (syn == 18) {
  y q[1];
}
if (syn == 27) {
  y q[2];
}
if (syn == 36) {
  y q[3];
}
if (syn == 45) {
  y q[4];
}
if (syn == 54) {
  y q[5];
}
if (syn == 63) {
  y q[6];
}
if (syn == 8) {
  z q[0];
}
if (syn == 16) {
  z q[1];
}
if (syn == 24) {
  z q[2];
}
if (syn == 32) {
  z q[3];
}
if (syn == 40) {
  z q[4];
}
if (syn == 48) {
  z q[5];
}
if (syn == 56) {
  z q[6];
}
cx q[0], q[1];
cx q[0], q[2];
cx q[0], q[3];
cx q[0], q[4];
cx q[0], q[5];
cx q[0], q[6];
cx q[1], q[0];
cx q[1], q[3];
cx q[1], q[5];
cx q[2], q[0];
cx q[2], q[1];
cx q[2], q[3];
cx q[2], q[6];
cx q[3], q[4];
cx q[3], q[5];
cx q[3], q[6];
swap q[4], q[5];
cx q[4], q[0];
cx q[4], q[2];
cx q[4], q[3];
cx q[4], q[6];
cx q[5], q[0];
cx q[5], q[1];
cx q[5], q[3];
cx q[5], q[6];
cx q[6], q[1];
cx q[6], q[2];
cx q[6], q[3];
cx q[6], q[4];
cx q[6], q[5];
h q[3];
h q[2];
h q[1];
