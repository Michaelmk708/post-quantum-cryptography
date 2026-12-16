Markdown# Post-Quantum Security & Cryptography Workshop

Hands-on lab repository for the **Computer Society of Kimathi (CSOK)** Cybersecurity session on **Quantum Computing Threats & Post-Quantum Cryptography (PQC)**.

---

## What You Will Learn & Build

1. **Classical vs. Quantum Factoring (`classicalvsqc.py`)**
   * Compares classical divisor search against a simulated **Shor’s Algorithm** quantum circuit using **Qiskit** and the **Inverse Quantum Fourier Transform (QFT)** to factor $N = 15$ by finding its hidden modular period ($r = 4$).
   * Demonstrates how classical factoring time explodes exponentially as key length increases.
2. **Post-Quantum TLS Readiness Scanner (`pqc-scanner.py`)**
   * Probes live HTTPS endpoints to inspect their negotiated **TLS version**, **Bulk Symmetric Cipher** (`AES-256`), **Key Exchange group** (`X25519MLKEM768` vs. classical `X25519`), and **Certificate Signature** (`ECDSA` / `RSA`).
   * Identifies which platforms are already protected against **Harvest Now, Decrypt Later (HNDL)** attacks and which remain vulnerable.

---

## Prerequisites

* **Python 3.11+**
* **OpenSSL 3.5+** *(required for probing hybrid `X25519MLKEM768` key exchange; older OpenSSL versions will still run the scanner in classical inspection mode)*

Check your versions:
```bash
python3 --version
openssl version
Quick SetupClone the repository and create an isolated Python virtual environment:Bashgit clone [https://github.com/](https://github.com/)<your-username>/post-quantum-security.git
cd post-quantum-security

python3 -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate

pip install -r requirements.txt
(If requirements.txt is not present, install directly with pip install qiskit qiskit-aer.)Running the LabsLab 1: Classical Factoring vs. Shor's Quantum CircuitRun the simulation to see Qiskit extract the hidden period $r = 4$ via QFT and compare it against classical scaling:Bashpython3 classicalvsqc.py
Lab 2: Live Post-Quantum TLS Readiness ScannerScan the default targets (cloudflare.com, google.com, github.com, dkut.ac.ke):Bashpython3 pqc-scanner.py
Or pass your own target domains as arguments:Bashpython3 pqc-scanner.py safaricom.co.ke openai.com discord.com
Key Concepts Cheat SheetComponentClassical StandardQuantum VulnerabilityNIST Post-Quantum ReplacementSymmetric EncryptionAES-128 / AES-256Weakened by Grover's Algorithm (halves bit security)AES-256 (128-bit post-quantum security; safe)Key ExchangeECDH (X25519, P-256), RSABroken by Shor's AlgorithmML-KEM (FIPS 203 — Hybrid X25519MLKEM768)Digital SignaturesECDSA (secp256k1, P-256), Ed25519, RSABroken by Shor's AlgorithmML-DSA (FIPS 204) / SLH-DSA (FIPS 205)HNDL (Harvest Now, Decrypt Later): Adversaries intercept and store encrypted traffic today to decrypt it once fault-tolerant quantum computers arrive.Mosca’s Theorem ($X + Y > Z$): If (Data Shelf-Life $X$) + (Migration Time $Y$) > (Time until Quantum Computer $Z$), your data is already at risk today.Further Interactive LearningIBM Quantum Learning: quantum.cloud.ibm.com/learningCryptoHack (Modular Arithmetic & Lattices): cryptohack.orgOpen Quantum Safe (liboqs): openquantumsafe.org