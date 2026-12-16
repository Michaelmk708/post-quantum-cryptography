import math
import time
from fractions import Fraction
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFT
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator

# --- PART 1: CLASSICAL FACTORING ---
def classical_factor(n: int):
    start = time.perf_counter()
    steps = 0
    for i in range(2, math.isqrt(n) + 1):
        steps += 1
        if n % i == 0:
            elapsed = time.perf_counter() - start
            return i, n // i, steps, elapsed
    return 1, n, steps, time.perf_counter() - start

# --- PART 2: QUANTUM SHOR CIRCUIT (N = 15) ---
def c_amod15(a, power):
    U = QuantumCircuit(4)
    for _ in range(power):
        if a in [7, 8]:
            U.swap(0, 1); U.swap(1, 2); U.swap(2, 3)
        if a in [7, 11, 13]:
            for q in range(4):
                U.x(q)
    U = U.to_gate()
    U.name = f"{a}^{power} mod 15"
    return U.control()

def quantum_factor_15():
    n_count = 8
    qc = QuantumCircuit(n_count + 4, n_count)
    for q in range(n_count):
        qc.h(q)
    qc.x(n_count)
    for q in range(n_count):
        qc.append(c_amod15(7, 2**q), [q] + [i + n_count for i in range(4)])
    qc.append(QFT(n_count, inverse=True), range(n_count))
    qc.measure(range(n_count), range(n_count))

    sim = AerSimulator()
    pm = generate_preset_pass_manager(backend=sim, optimization_level=1)
    counts = sim.run(pm.run(qc), shots=512).result().get_counts()

    for bitstring, _ in sorted(counts.items(), key=lambda x: x[1], reverse=True):
        phase = int(bitstring, 2) / (2**n_count)
        r = Fraction(phase).limit_denominator(15).denominator
        if r % 2 == 0 and r > 0:
            p = math.gcd(pow(7, r // 2) - 1, 15)
            q = math.gcd(pow(7, r // 2) + 1, 15)
            if 1 < p < 15 and 1 < q < 15:
                return p, q, r

print("=== 1. PROOF OF CONCEPT: FACTORING N = 15 ===")
p, q, steps, t = classical_factor(15)
print(f"[Classical] 15 = {p} x {q} | Steps: {steps} | Time: {t:.6f}s")

qp, qq, period = quantum_factor_15()
print(f"[Quantum]   15 = {qp} x {qq} | Found Hidden Period r = {period} via QFT")

print("\n=== 2. WATCH CLASSICAL TIME EXPLODE AS DIGITS GROW ===")
test_semiprimes = [
    ("5-digit  (15 bits)", 10403),                 # 101 * 103
    ("12-digit (40 bits)", 10000019 * 10000079),   # ~10^14
    ("16-digit (53 bits)", 100000007 * 100000037), # ~10^16
    ("18-digit (60 bits)", 1000000007 * 1000000009)# ~10^18 (Watch terminal stall!)
]

for label, num in test_semiprimes:
    p, q, steps, t = classical_factor(num)
    print(f"{label} -> {p} x {q} | Checked {steps:,} divisors | Time: {t:.4f}s")