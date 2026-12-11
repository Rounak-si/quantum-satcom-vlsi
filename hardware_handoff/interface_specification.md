# Combinational module interfaces

| Module pair | W | R | Packet from MSB to LSB | Syndrome from MSB to LSB |
|---|---:|---:|---|---|
| parity_tx / parity_rx | parameter DATA_WIDTH >= 1 | 1 | data, P | S |
| crc3_tx / crc3_rx | 4 | 3 | A B C D r2 r1 r0 | s2 s1 s0 |
| hamming74_tx / hamming74_rx | 4 | 3 | A B C D p1 p2 p4 | s1 s2 s4 |
| grid2x2_tx / grid2x2_rx | 4 | 4 | A B C D row0 row1 col0 col1 | sr0 sr1 sc0 sc1 |

Each pair is a separate build-time design. Only parity accepts an arbitrary positive DATA_WIDTH. Use one consistent code and width at both ends. Packet length L=W+R. Index zero is the least-significant RTL bus bit. A is data_i[W-1] and packet_o[L-1].

| Module | Port | Direction | Width | Behavior |
|---|---|---|---:|---|
| *_tx | data_i | in | W | Stable unsigned parallel payload |
| *_tx | packet_o | out | L | Systematic encoded packet, including payload |
| *_rx | packet_i | in | L | Received binary packet, including its received checks |
| *_rx | packet_o | out | L | Exact wire-through of packet_i |
| *_rx | syndrome_o | out | R | Received check bits XOR checks recomputed from received data |
| *_rx | error_o | out | 1 | 1 if any syndrome bit equals 1 |
| channel testbench | tx_packet, error_mask | in | L each | Same packing on both inputs |
| channel testbench | rx_packet | out | L | Bitwise XOR of the two inputs |

All 2^W binary TX values and all 2^L binary RX values are legal. The Boolean contract covers binary 0/1 inputs after settling. Unknown and high-impedance values are outside the functional vector set. Combinational modules have no reset, clock, ready, valid or stored state. Every output is defined for every legal input. Data-valid at this boundary means its producer has allowed the combinational path to settle. A separate synchronous wrapper is specified in timing_specification.md.

Hamming syndrome packing is deliberately explicit. The displayed vector 100 means s1=1,s2=0,s4=0. To diagnose a *known* single error, its conventional position is s1+2*s2+4*s4. This integer is not the unsigned value of the displayed vector. Automatic correction is outside this interface.
