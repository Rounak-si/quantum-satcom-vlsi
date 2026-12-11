# Timing contract

The recommended TX and RX cores are static combinational functions with zero architectural cycles. Their propagation time is finite and library dependent. error_o, syndrome_o and packet_o belong to the same settled input. Transient values during input changes carry no meaning. Clock period, input/output delay, electrical load and PVT corner belong to the subsequent implementation constraints.

## Optional registered receiver wrapper

Proposed module name telemetry_rx_reg. Select the underlying code at elaboration. Inputs are clk, rst, in_valid and packet_i[L-1:0]. Outputs are out_valid, packet_o[L-1:0], syndrome_o[R-1:0] and error_o. Clock, reset and both valid signals are one bit. Active-high synchronous reset has priority. On a reset edge set every output register to zero. When rst=0, sample in_valid and packet_i on each rising edge. After that edge, out_valid equals sampled in_valid. If sampled in_valid=1, outputs hold the corresponding combinational RX results. If zero, drive packet, syndrome and error outputs to zero. There is no backpressure. One word can be accepted per edge. A source launching after edge k sees its result after edge k+1. A second wrapper on TX would add one more registered stage. The test channel itself contributes zero cycles.

| Edge | rst | in_valid | Sampled packet | out_valid after edge | packet_o | syndrome_o | error_o |
|---|---:|---:|---|---:|---|---|---:|
| k | 1 | 1 | any | 0 | 00000 | 0 | 0 |
| k+1 | 0 | 1 | 10111 | 1 | 10111 | 0 | 0 |
| k+2 | 0 | 1 | 10110 | 1 | 10110 | 1 | 1 |
| k+3 | 0 | 0 | any | 0 | 00000 | 0 | 0 |

For the later RTL testbench, drive inputs before the active edge, respect setup/hold constraints and sample registered outputs after updates settle. Test back-to-back valid inputs, isolated bubbles, reset while valid, and valid immediately after reset. These are proposed RTL acceptance tests. The quantum experiments exercise the combinational mapping.
