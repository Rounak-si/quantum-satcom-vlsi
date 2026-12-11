# Telemetry detector architecture handoff

**First implementation:** Parameterized even-parity transmitter and packet-preserving receiver. **Portfolio implementation:** A four-bit parallel CRC encoder and syndrome checker. The Hamming and two-dimensional variants have compatible verification records and provide alternate check matrices. The public hardware boundary is a pair of combinational modules. The channel belongs to the verification environment. The student owns RTL, synthesis, STA and physical design.

## System and control

![Transmitter, channel and receiver](circuit_diagrams/system.png)

1. A source presents a binary payload. The leftmost payload character is A and maps to the most significant RTL input bit.
2. The transmitter wires through the data and generates check bits. The packet bus concatenates data then checks.
3. A testbench XORs the transmitted packet with an equal-width mask. A mask bit of one flips exactly its corresponding packet bit, including any check bit. A real receiver accepts the received bus directly.
4. The receiver wires through every received bit, generates independent syndrome bits and OR-reduces them to one error flag. An all-zero syndrome means no error detected. A nonzero syndrome means the received word violates the configured code. There is no correction or retransmission controller.
5. For a combinational interface there is no sequencing signal. For an optionally registered receiver the valid bit travels with the packet. Details are in timing_specification.md.

## Register and wire contract

Data width W, number of check bits R and packet length L=W+R. Qiskit wire q[i] holds character i in a displayed packet, so q[0] corresponds to packet[L-1]. For four data bits q[0:4] represent A,B,C,D in that order. Wires q[W] through q[L-1] are zero at TX entry and become useful check outputs. Receiver wires q[L] through q[L+R-1] start at zero and become useful syndrome outputs. These are independent of the incoming checks. The experiments reuse packet wires across the channel. The general TX and RX are reversible XOR-additions into arbitrary initial targets. The defined systematic interfaces require zero targets.

A nominal receiver has L+R qubits and no scratch. The classical output err is obtained by comparing the measured syndrome to zero. The measured circuit implements no extra OR gate. In CMOS the flag needs an OR reduction when R>1. Data and packet-through outputs are useful to the system even when an individual integration elects to leave the tap unconnected. Restored clean scratch counts separately from garbage.

## Physical design entry points

For single parity, lay out a reduction tree and run synthesis with balanced timing constraints. A serial XOR expression denotes the same Boolean result. In a quantum circuit one target can participate in only one CNOT per layer. In ordinary CMOS new XOR outputs can branch or feed independent gates. A four-data-bit encoder can use three two-input XORs across two levels. A five-bit RX can use four across three levels. A W-bit reduction needs W-1 two-input XORs and admits ceiling(log2 W) balanced levels before mapping.

For CRC, two or three check equations consume each changed data input. A shared B XOR C node can feed the first and second equations, while A XOR B can feed the third. Sharing can save gates but increase fan-out or change the critical path. Compare shared and independent reductions under identical libraries, output loads, clock constraints and placement conditions. For Hamming and grid, the row lists in boolean_equations.md specify equivalent trees. The library may combine gates or restructure logic. Measure delay, area, switching power, fan-out and slack after technology mapping. No numerical ASIC metrics have been measured here.

An optional register cut after first-level XORs must delay bypass data, received check bits and valid by exactly the same number of edges. Specify any added latency as a distinct interface revision. No physical qubit-to-standard-cell mapping is assumed.

## Circuit drawings and netlists

The files in circuit_diagrams/ include classical equation networks, the system view and editable SVGs. The diagrams/ directory contains canonical Qiskit TX and RX drawings for every code, the four primitive gates and four parity generator variants. The per-code gate schedule in gate_connections.csv is ordered first by subsystem then gate index. Apply every listed CNOT to the two named wires in that order. The packet and syndrome bit labels are fixed in boolean_equations.md.
