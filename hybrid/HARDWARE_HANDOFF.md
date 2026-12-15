# Hybrid platform hardware handoff, interface v2

Target • parallel Boolean telemetry processing and one synchronous classical event controller. The original detector interfaces are specified in [v1 ports](../hardware_handoff/interface_specification.md), [equations](../hardware_handoff/boolean_equations.md), [timing](../hardware_handoff/timing_specification.md), and [verification](../hardware_handoff/verification_specification.md). Program v1 and v2 share the four-bit MSB-first ABCD payload convention.

## Subsystems and buses

| Module | Inputs | Outputs | Contract |
|---|---|---|---|
| parity_tx/rx, crc3_tx/rx, hamming74_tx/rx, grid2x2_tx/rx | v1 payload or received packet | v1 systematic packet or packet-through, syndrome, error | Existing purely combinational interfaces and vectors remain authoritative |
| hamming74_correct | rx_i[6:0] | rx_o[6:0], syndrome_o[2:0], mask_o[6:0], data_o[3:0], status_o[1:0] | All 128 RX words accepted; correction assumes at most one error |
| secded84_tx | data_i[3:0] | tx_o[7:0] | Output ABCD p1 p2 p4 overall, MSB first |
| secded84_correct | rx_i[7:0] | rx_o[7:0], syndrome_o[3:0], mask_o[7:0], data_o[3:0], status_o[1:0] | All 256 RX words accepted; overall parity is checked across all eight bits |
| syndrome_rom | code_i[2:0], value_i[7:0] | opcode_o[3:0], argument_o[3:0] | Combinational, all supported code/address decisions in syndrome_rom.csv |
| bell_decode | bell_i[1:0] | opcode_o[3:0] | 00 KEEP, 01 Z, 10 X, 11 XZ. Argument 0 identifies the session's destination |
| sample_accum and release_compare | A_basis, B_basis, A_bit, B_bit, sample_valid, threshold_bp[13:0], min_sample[23:0], finalize_flags[3:0] | sift/drop, samples[23:0], errors[23:0], release/reject | Synchronous update under accepted controller events; equations below |
| event_controller | clock, synchronous reset, event/command handshakes, configuration interface | command, done, fault and status | One pending event or one held response. Ref model in controller.py |
| reversible primitive Boolean maps | X(t), CX(c,t), CCX(a,b,t), CSWAP(c,a,b) | all controls plus transformed targets | t XOR 1, t XOR c, t XOR (a AND b), or two conditional multiplexers. Original 22-row truth table in results/raw_data/gate_truth.csv |

For all purely combinational modules in this table, every listed input is binary and code-specific unused combinations have the documented FAULT response. No clock, reset or valid signals are required for the combinational function. The caller samples after propagation settles. External ready/valid wraps the whole event in the registered controller. A complete packet arrives as one bus transfer. Truncation and reversal of leading zeros when importing CSV are common sources of testbench mismatches.

## Correction equations and bit order

Use the v1 even Hamming check bits p1=A XOR B XOR D, p2=A XOR C XOR D, p4=B XOR C XOR D. The SECDED eighth bit G equals parity of ABCD,p1,p2,p4. RX substitutes the received data and XORs each recomputed check with its received check. Address a=s1+2s2+4s4. For SECDED, g equals parity across all eight received packet bits. The parallel syndrome_o bus is packed {s1,s2,s4} or {s1,s2,s4,g}. Controller value_i instead uses integer a in bits 2:0 and g in bit 3. Thus parallel syndrome 1001 converts to event value 1001 for this example, while parallel 1000 converts to 0001. The complete packing rule is essential.

| a | g | SECDED mask | status encoding |
|---|---|---|---|
| 0 | 0 | all zero | 00 clean |
| nonzero | 1 | one at conventional position a | 01 applied |
| 0 | 1 | one at final overall parity bit | 01 applied |
| nonzero | 0 | all zero | 10 uncorrectable |

Hamming7 ignores g. Address zero selects clean, otherwise apply one correction. Map conventional Hamming positions [3,5,6,7,1,2,4] to packet character indices [0,1,2,3,4,5,6]. For width L, character j maps to bus bit L-1-j. Extend with character 7 for G. data_o = top four bits of rx_i XOR mask_o. rx_o wires through rx_i. With uncorrectable status the payload output passes through and downstream logic must discard it. For three or more SECDED flips a plausible applied or clean status can accompany an incorrect payload. Higher-weight behavior for every word is in the vectors.

The reversible circuit first computes the syndrome, uses negative controls implemented with paired X gates, and computes equality indicators into the mask. Scratch conjunctions uncompute in reverse order. Copy the four data bits to a zero output and XOR the four matching mask bits. The input packet, syndrome and mask remain available to invert the map. Hamming uses 7+3+7+4+1 wires, SECDED uses 8+4+8+4+2. Only the final 1 or 2 wires are temporary scratch. In a conventional implementation these are Boolean intermediates. The synthesizer can share or eliminate nodes. Tables for both whole words and syndrome lookup are in the standard run.

## Top-level event interface

All signals use one rising-edge clock domain. The event producer synchronizes detector data and classifies optical/electrical measurements before presenting an event. Reliable crossing from another clock requires an external asynchronous FIFO. Command consumers map a logical argument to the hardware runner for the active experiment.

| Port | Dir | Width | Meaning |
|---|---|---:|---|
| clk, rst | in | 1 each | Positive-edge clock, active-high synchronous reset |
| evt_valid, evt_ready | in, out | 1 each | Transfer at edge with both asserted and rst low |
| evt_word | in | 32 | [31:28] type, [27:25] code, [24:17] tag, [16:8] reserved zero, [7:0] value |
| evt_parity | in | 1 | XOR of all 32 event bits. Detect every single-bit transport fault, including parity-wire faults |
| cmd_valid, cmd_ready | out, in | 1 each | Hold command, tag and argument until accepted |
| cmd_op, cmd_arg, cmd_tag | out | 4, 4, 8 | Encoded operation, zero-based physical data-wire index for the chosen code, echoed event tag |
| done | out | 1 | cmd_valid AND cmd_ready AND NOT rst at the edge; completion of classical dispatch |
| fault_o, active_o | out | 1 each | Sticky fault until reset; QKD session open |
| cfg_wr, cfg_ack | in, out | 1 each | Word write accepted on a free idle edge outside an active session |
| cfg_addr, cfg_wdata, cfg_rdata | in, in, out | 8, 32, 32 | Byte address and unsigned aligned CSR bus. Read mux is combinational |

When rst is high the transfer and completion strobes are suppressed. On the reset edge clear both buffers, fault, active and counters. Restore threshold to 1100 and minimum sample to 128. During an unasserted cmd_valid the command payload is don't-care; cycle vectors drive KEEP,0,0. Tags echo caller values and can wrap. A single request can be outstanding. Commands on a stalled output stay stable. One receive slot and one response register never hold two different transactions simultaneously. No bypass on an output-drain edge. Host and quantum device acknowledgement of actual pulse completion occur outside this classical dispatch interface.

## Events and commands

| Type | Code/value | Decision |
|---|---|---|
| 0 SYN | Code 0 bit, 1 phase, 2 Shor, 3 Steane, 4 Hamming7, 5 SECDED. Unused high syndrome bits zero | ROM gives Pauli and wire index, APPLIED and packet index, KEEP, UNCORRECTABLE or FAULT |
| 1 SAMPLE | Code=0. value[3:0]={A basis,B basis,A bit,B bit}. High bits zero | During active session, DROP mismatched bases. Otherwise increment sample_count and mismatch_count on differing bits, return SIFT. Only publicly disclosed test bits enter these counters |
| 2 BELL | Code=0, value[1:0] measurement integer, other bits zero | Bit 0 controls Z and bit 1 controls X. XZ applies X then Z; their order differs only by global phase |
| 3 FINAL | Code=0. Bits [3:0]={authentication passed, protocol witness passed, reconciliation/tag verified, positive PA length}. Other bits zero | During active session output RELEASE iff all four flags set, fault clear, count>=min_sample and qber comparison passes. Otherwise REJECT. Close the session |
| 4 START | Code=0, value=0 | Clear sample/error counts and open or restart a session. Preserve sticky fault |
| Other | malformed event, parity mismatch or counter overflow | Set sticky fault and emit FAULT |

Encoding by ordinal: KEEP=0, X=1, Y=2, Z=3, XZ=4, APPLIED=5, UNCORRECTABLE=6, SIFT=7, DROP=8, RELEASE=9, REJECT=10, FAULT=11, START=12. Codes 13–15 reserved. For a transport fault the echoed tag is the received (possibly corrupted) value. Discard fault responses at system level. A detected double data error is an ordinary uncorrectable error response; it does not indicate controller corruption.

## Registers, timing and acceptance

| Byte address | Access | Width | Reset | Function |
|---|---|---:|---:|---|
| 0x00 | RW | 14 | 1100 | Maximum QBER in basis points, valid 0..10000 |
| 0x04 | RW | 24 | 128 | Minimum public sample count, valid 1..16777215 |
| 0x08 | RO | 24 | 0 | Accepted matched test bits |
| 0x0C | RO | 24 | 0 | Mismatch count |
| 0x10 | RO | 2 | 0 | bit0 active, bit1 sticky fault |

Unused CSR read bits are zero. Unknown addresses read zero. Reject invalid or busy writes with cfg_ack=0. If a valid configuration write and new event contend at an idle edge, the accepted write takes priority and evt_ready=0 for that edge. Invalid writes leave evt_ready governed by the normal handshake. Count overflow latches fault and suppresses the increment. The parity shadow stores XOR-reductions of both counters combined. Compare with current counters each non-reset clock. Regenerate shadow only on a committed state update. It detects sampled single counter-bit corruption; an even number of flips can cancel.

FSM: IDLE accepts the event -> WORK decrements a remaining-cycle counter -> RESPONSE holds until cmd_ready -> IDLE. The fixed policy uses three WORK edges for all events. The adaptive policy uses one for nonsyndrome or zero-syndrome events and three otherwise. If an event is accepted at edge k and WORK takes L edges, the command becomes visible after edge k+L and earliest output handshake is edge k+L+1. Earliest next input handshake is k+L+2; with always-ready output this is 3 or 5 clocks per event. Both policies run identical checks. Invalid events still undergo validation before any command. Threshold comparison uses unsigned products errors*10000 <= qber_bp*count in at least 38 bits. The arithmetic avoids division. A sampled QBER of exactly the threshold passes this comparison.

## Independent RTL roadmap

1. Implement v1 parity/CRC/Hamming/grid cores using the saved bus contracts. Run their original exhaustive vectors.
2. Add the two correction decoders and compare every column in correction_vectors.csv. Keep received packet taps and status with the payload.
3. Implement the combinational lookup and counter/CSR blocks. Replay syndrome_rom.csv, controller_vectors.csv and the reset/stall/config regressions in tests_v2.py. Use the cycle vectors with cmd_ready stalls. Compare commands only when valid and demand stable payload while stalled.
4. Integrate the event FSM with an authenticated host-side QKD postprocessor. FINAL flags are trusted results from the host. It performs public discussion, CHSH estimation, finite-sample decisions, verification and privacy amplification. The command RELEASE gates use of independently verified endpoint output.
5. Synthesize fixed and adaptive variants with identical loads, corners, target clocks and traffic traces. Measure gate-level switching activity, area, setup/hold slack and energy/event after physical implementation. Present cycle counts from this study as model results.

A classical chip can implement XOR, equality gates, multiplexers, counter logic, HMAC or hashing engines, and the measurement-to-command interface. The quantum backend or physical optical/QPU system supplies coherent rotations, entanglement, syndrome measurement, photons, memory and quantum feedforward operations. The project supplies reference software and a handoff. The student owns all HDL, timing closure and physical implementation.
