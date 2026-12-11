# Literature review

This targeted review covers reversible logic, classical linear codes, compiler costs and telemetry standards. The evidence register contains 19 primary works and standards. Searches used publication titles, reversible parity, reversible Hamming, cyclic shift registers, space telemetry CRC, depth/ancilla trade-offs and aerospace fault tolerance. Publisher records, author copies, NASA NTRS and the CCSDS catalogue were consulted on 11 December 2026. This is a targeted engineering review. A paywall or indexed excerpt is explicitly marked. No numeric comparison between gate libraries, QCA cells, ASIC area or simulated qubits is normalized without a common experiment.

## Findings across the sources

Landauer's thermodynamic limit applies to erasure under defined physical conditions. Bennett shows how retaining an output and reversing the computation releases working storage. Neither line of argument fixes CMOS switching energy. On basis states a reversible gate is a permutation, and its linear extension is unitary. CNOT and Toffoli preserve their controls, while Fredkin conditionally swaps two targets. These facts justify the Boolean embedding used here. They do not create a reason to expect a quantum speedup.

Reversible parity generators and complete communication examples already appear in Shukla, Galadima and Kundu. The informative comparison here is the cost of the *same* output contract: useful data preserved, target available, temporary wires clean. Patel and colleagues address arbitrary linear maps. Moore and Nilsson and Jiang and colleagues relate parallelism to workspace. For this structured map a simple connectivity argument gives a tighter gate-count lower bound than a general synthesis theorem.

Hamming and Koopman motivate a minimum-distance and packet-length analysis. Grassl and Beth provide an explicit precedent for realizing polynomial operations as reversible networks, although their main application is cyclic quantum coding. Our CRC protects a classical basis-encoded payload. The reversible Hamming QCA literature uses a different technology and may include correction. This report compares detection-only receivers. A four-bit payload permits exhaustive tests of every corrupted packet at both endpoints.

Noble and the CCSDS publications place frame checking within a larger communication system. The transfer-frame CRC uses 16 bits and a prescribed preset. The research example uses three bits and a zero preset. Deepa and Beulet study internal arithmetic faults relevant to aerospace reliability. Their fault injection and synthesis results do not demonstrate the radiation tolerance of a telemetry checker. The review found no verified flight use of this specific architecture.

## Evidence by publication

### Irreversibility and Heat Generation in the Computing Process

Rolf Landauer (1961). IBM Journal of Research and Development. Access level: Full text accessed. Bistable information-bearing devices. Models erasure, switching and thermal fluctuations. Erasing an unbiased bit in an isothermal reset has a limiting heat cost kBT ln 2. Ideal limits do not determine standard-cell energy. Distinguishes information loss from implementation dissipation. Follow-up question: Measure circuit power under an explicit CMOS workload. [Primary source](https://www.dna.caltech.edu/courses/cs191/paperscs191/landauer1961.pdf)

### Logical Reversibility of Computation

Charles H. Bennett (1973). IBM Journal of Research and Development. Access level: Indexed primary text excerpts. Reversible simulation with history and output copying. Compute, retain output, reverse computation. Working storage can return to its initial condition while retaining the result. Time and temporary storage are resources. Motivates data restoration in the tree variants. Follow-up question: Quantify cleanup overhead under fixed connectivity. [Primary source](https://www.cs.princeton.edu/courses/archive/fall04/cos576/papers/bennett73.html)

### Conservative Logic

Edward Fredkin, Tommaso Toffoli (1982). International Journal of Theoretical Physics. Access level: Full text accessed. Controlled exchange and conservative computational networks. Constructive models including idealized collisions. Universal computation is compatible with reversible conservation constraints. Physical models are idealizations. Fredkin is a controlled exchange; distinguish invertibility from weight conservation. Follow-up question: Account for physically used outputs in each implementation. [Primary source](https://www.cs.princeton.edu/courses/archive/fall06/cos576/papers/fredkin_toffoli82.pdf)

### Quantum Mechanical Computers

Richard P. Feynman (1985). Optics News. Access level: Full text accessed via Princeton PDF. Computing with reversible primitive operations. Builds a computation model using controlled operations. Classical reversible operations can be embedded in quantum dynamics. The construction does not establish speedup for parity. Gives the basis-state interpretation of controlled gates. Follow-up question: Record logical gates and hardware assumptions separately. [Primary source](https://doi.org/10.1364/ON.11.2.000011)

### Error Detecting and Error Correcting Codes

Richard W. Hamming (1950). Bell System Technical Journal. Access level: Full text accessed via Yale PDF. Systematic binary codes with position checks. Construction from parity check groups and distance. Distinct check patterns identify isolated single errors. Correction guarantees depend on the error model and code distance. Basis for the seven-bit detector and its independent position oracle. Follow-up question: Compare missed masks and burst locations under explicit wire order. [Primary source](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x)

### Efficient Synthesis of Linear Reversible Circuits

Ketan N. Patel, Igor L. Markov, John P. Hayes (2003). arXiv preprint quant-ph/0302002. Access level: Full text accessed. CNOT synthesis of invertible binary transformations. Block elimination and matrix decomposition. Improves worst-case asymptotic gate count to order n squared over log n. General matrix bounds need not be tight for one parity row. Positions CNOT accumulation as structured linear synthesis. Follow-up question: Prove a problem-specific bound under stated gates. [Primary source](https://arxiv.org/abs/quant-ph/0302002)

### Some Notes on Parallel Quantum Computation

Cristopher Moore, Martin Nilsson (1998). arXiv preprint quant-ph/9804034. Access level: Full text accessed. Parallel CNOT gadgets with temporary wires. Constructive depth analysis. CNOT-only circuits can be parallelized to logarithmic depth with workspace. Unrestricted interaction assumptions affect implementation cost. Motivates balanced compute and cleanup. Follow-up question: Compare mapped depth after routing and restoring all data. [Primary source](https://arxiv.org/abs/quant-ph/9804034)

### Optimal Space-Depth Trade-Off of CNOT Circuits in Quantum Logic Synthesis

Jiaqing Jiang, Xiaoming Sun, Shang-Hua Teng, Bujiao Wu, Kewen Wu, Jialin Zhang (2019). arXiv:1907.05087, revised 2022. Access level: Abstract only. General linear transformations with ancillary space. Asymptotic upper and lower bounds for parallel synthesis. Reports an optimal worst-case space-depth trade-off. Asymptotic result for general CNOT circuits. Supports reporting scratch and depth jointly. Follow-up question: Benchmark finite structured telemetry instances. [Primary source](https://arxiv.org/abs/1907.05087)

### Cyclic Redundancy Code (CRC) Polynomial Selection For Embedded Networks

Philip Koopman, Tridib Chakravarty (2004). International Conference on Dependable Systems and Networks. Access level: Full text accessed. Binary CRC families for embedded frames. Exhaustive polynomial search at specified lengths. Good polynomial choices depend on message length and required Hamming distance. Testing one payload length cannot establish performance at other lengths. Motivates frame-specific exhaustive spectra for the toy CRC. Follow-up question: Extend to mission-defined frame lengths and mask distributions. [Primary source](https://users.ece.cmu.edu/~koopman/roses/dsn04/koopman04_crc_poly_embedded.pdf)

### Cyclic Quantum Error-Correcting Codes and Quantum Shift Registers

Markus Grassl, Thomas Beth (1999). arXiv preprint quant-ph/9910061. Access level: Full text accessed. Quantum linear feedback and feed-forward registers. Derives cyclic shift and linear maps for polynomial operations. Shows quantum circuits for cyclic encoding, decoding and syndrome operations. Addresses quantum codes as well as classical primitives; endpoints differ. Provides prior art for reversible polynomial-division circuitry. Follow-up question: Compare serial reversible LFSR with our short parallel systematic map. [Primary source](https://arxiv.org/pdf/quant-ph/9910061)

### Optimized Even/Odd Parity Generator/Checker Circuits with Reversible Logic Approach

Vandana Shukla, O. P. Singh, G. R. Mishra (2020). International Journal of Advanced Science and Technology. Access level: Abstract only. Three reversible generator/checker approaches. Compares gate and garbage metrics with Xilinx/ModelSim flow. Reports construction and comparison of parity implementations. Accessible abstract has insufficient netlist detail for numeric normalization. Direct prior work on the project baseline. Follow-up question: Match data preservation and cost library before comparing counts. [Primary source](https://sersc.org/journals/index.php/IJAST/article/view/30299)

### QCA Based Design of Reversible Parity Generator and Parity Checker Circuits for Telecommunication

B. Y. Galadima, G. S. M. Galadanci, S. M. Gana, A. Tijjani, M. Ibrahim (2023). NIPES Journal of Science and Technology Research. Access level: Publisher abstract and paper excerpts. Three-bit odd parity using a Feynman gate layout. QCADesigner simulation and energy modeling. Reports 23 generator cells and 40 checker cells. QCA cell counts do not convert to logical CNOT counts or CMOS PPA. Earlier communication-chain application. Follow-up question: Repeat comparisons only under a common technology. [Primary source](https://journals.nipes.org/index.php/njstr/article/view/669)

### Parity generator-checker based nano communication network using reversible quantum majority voter

Arpita Kundu, Jadav Chandra Das, Bikash Debnath, Debashis De (2025). Nano Communication Networks. Access level: Publisher preview only. Majority voter, parity generator and checker. Combines reversible primitives in a communication example. Publisher preview describes even/odd parity circuits using IBM Quantum tools. Preview alone cannot substantiate backend or full performance details. A combined transmitter/checker is established prior work. Follow-up question: Compare equivalent IO and complete mask coverage. [Primary source](https://doi.org/10.1016/j.nancom.2025.100594)

### QCA-BASED design of reversible hamming code encoding, decoding and correcting circuits

Bahijja Yahaya Galadima, Garba Shehu Musa Galadanci (2024). International Journal of Basic and Applied Sciences. Access level: Full text accessed via publisher PDF. QCA code-generation and error-detection components. Cell layouts simulated in QCADesigner and QCADesigner-E. Reports an 11-cell generator component and 21-cell detector component. Component size and logic convention differ from our full seven-bit detector. Prior reversible Hamming hardware design. Follow-up question: Retain a common packet format and specify diagnostic versus correction behavior. [Primary source](https://www.sciencepubco.com/index.php/IJBAS/article/view/32777)

### Fault-tolerant MAC unit with enhanced reliability and power efficiency with reversible logic gates

Deepa M, Augusta Sophy Beulet P (2025). Engineering Research Express. Access level: Publisher abstract only. Reversible-gate arithmetic for fault-tolerant FIR processing. Simulated injected upsets and semi-custom synthesis against TMR. Reports gains relative to its own TMR arithmetic baseline. Space-motivated simulation; no deployment or qualification result transferred here. Highlights difference between internal upsets and link corruption. Follow-up question: Develop a separately justified radiation fault model if needed. [Primary source](https://doi.org/10.1088/2631-8695/ae275d)

### Error coding simulations in C

Viveca K. Noble (1994). NASA/ASEE Summer Faculty Fellowship Program research reports. Access level: NASA abstract only. Modular telemetry link simulation. Combines frame formation, error generation and concatenated coding. Describes verification of a Reed-Solomon implementation within the simulator. Much more complete link and coding chain than this packet experiment. Historical basis for modular channel experiments. Follow-up question: Use realistic post-decoder residual error distributions in a later study. [Primary source](https://ntrs.nasa.gov/citations/19950012583)

### TM Space Data Link Protocol

CCSDS (2021). CCSDS 132.0-B-3. Access level: Standard text, section 4.1.6. Transfer-frame error control field. Normative packet ordering, polynomial and preset specification. Defines an optional/configuration-dependent 16-bit field with generator x^16+x^12+x^5+1. A small zero-preset four-bit experiment does not implement this frame protocol. Sets the boundary of any telemetry applicability claim. Follow-up question: A standards-based follow-on needs bit order, preset, frame and conformance vectors. [Primary source](https://ccsds.org/Pubs/132x0b3.pdf)

### TM Synchronization and Channel Coding

CCSDS (2026). CCSDS 131.0-B-6, Issue 6. Access level: Official edition record and full PDF accessed. Synchronization and channel coding for synchronous space links. Normative channel-coding and synchronization procedures. Separates coding responsibilities from the transfer-frame protocol. No modem, synchronization or FEC decoder is implemented here. Shows where residual corruption enters the experimental checker. Follow-up question: Evaluate post-FEC burst statistics. [Primary source](https://ccsds.org/view/bluebooks/entry/4803/)

### Tackling the Qubit Mapping Problem for NISQ-Era Quantum Devices

Gushu Li, Yufei Ding, Yuan Xie (2018). arXiv preprint 1809.02573. Access level: Abstract only. Bidirectional SWAP-based mapping heuristic. Heuristic search over qubit placements and swaps. Introduces SABRE for restricted hardware connectivity. A routing heuristic does not establish optimality. Explains why mapping policy and topology accompany our counts. Follow-up question: Repeat controlled trials with placement/routing sweeps. [Primary source](https://arxiv.org/abs/1809.02573)

## Implementation references

Qiskit labels q[0] as wire zero and prints the highest classical index on the left. Aer associates a quantum error with an instruction and readout errors with measurement. These conventions determine the decoding of measured strings and the scope of each noise experiment. [IBM bit ordering](https://quantum.cloud.ibm.com/docs/en/qiskit/bit-ordering) · [IBM noise models](https://quantum.cloud.ibm.com/docs/en/qiskit/build-noise-models) · [Aer simulator reference](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)
