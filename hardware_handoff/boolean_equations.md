# Boolean equations and execution order

All additions below are XOR over GF(2). Uppercase A,B,C,D denote the data from MSB to LSB. In receiver equations substitute received values, including received check bits. For row j define f_j(data). TX assigns check[j]=f_j(data). RX assigns syn[j]=f_j(received data) XOR received_check[j]. The useful data and the full received packet pass through.

| Circuit | Check wire | f_j in packet order |
|---|---|---|
| Parity | P | XOR of all W data bits |
| CRC-3 | r2, r1, r0 | A XOR B XOR C / B XOR C XOR D / A XOR B XOR D |
| Hamming(7,4) | p1, p2, p4 | A XOR B XOR D / A XOR C XOR D / B XOR C XOR D |
| Grid | row0, row1, col0, col1 | A XOR B / C XOR D / A XOR C / B XOR D |

For every listed expression, initialize its own target to zero, CNOT each listed input into it in left-to-right order. At RX perform one additional CNOT from the corresponding received check bit into that syndrome target. For a standalone reversible block with target t, its output is t XOR f_j. Running the gates in reverse restores t. The primitive Pauli X maps t to NOT t. Feynman maps (a,t) to (a,t XOR a). Toffoli maps (a,b,t) to (a,b,t XOR (a AND b)). Fredkin with control c outputs c, (c ? b : a), (c ? a : b). The selected detectors use linear parity functions and require no Toffoli or Fredkin gates.

## Baseline worked example

For 1011, the target traces 0,1,1,0,1. The packet is 10111. With mask 00001 the received word is 10110 and S=1. With mask 11000 the receiver sees 01111 and S=0 despite corruption. Algebraically S = XOR(e_i), since every transmitted bit cancels in the syndrome. For independent channel inversions of probability p and packet length L, Pr[S=1]=(1-(1-2p)^L)/2. The undetected-corruption probability per transmitted packet equals 1-Pr[S=1]-(1-p)^L.

## CRC convention

Use g(x)=x^3+x+1, explicit binary divisor 1011, degree 3, direct polynomial division over GF(2). Initialize remainder to 000. No input/output reflection, final XOR, preset or padding beyond appending three zero coefficients to the payload dividend. A is the x^3 coefficient in the four-bit message, and x^6 in the seven-bit codeword. Append remainder r2,r1,r0 (most significant first) so the transmitted polynomial is divisible by g. Received syndrome is the three-bit remainder of the entire seven-bit received word divided by g, with no further appended zeros. Dividing x^6,x^5,x^4,x^3 gives 101,111,110,011 respectively. Summing selected columns yields the table above. For example 1000 encodes as 1000101. Because g has a nonzero constant term, every nonzero burst of span <=3 is detected, including bursts whose interior contains zeros. The error mask 0001011 is an undetected four-position-span burst.

## Hamming and grid

The conventional Hamming positions are 1=p1, 2=p2, 3=A, 4=p4, 5=B, 6=C, 7=D. XORing the conventional position numbers of all set received bits yields the three syndrome checks. All single errors give distinct nonzero syndromes. Every two-bit error flags in detection-only mode. A correcting decoder that assumes a single error could miscorrect two. Extended Hamming adds an overall parity bit to distinguish single from double errors under that model. That extension is outside this implementation.

Grid geometry is [A B] over [C D]. Protect both rows and both columns and append all four checks, with no corner parity bit. One data flip plus its row and column checks is undetected (mask 10001010). Flipping all four data bits also leaves every check satisfied. Code distance concerns errors in any transmitted position, including checks.
