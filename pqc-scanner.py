import socket
import ssl
import subprocess
import re
import sys

TARGETS = [
    "cloudflare.com",
    "google.com",
    "github.com",
    "dkut.ac.ke",
]

def openssl_supports_mlkem() -> bool:
    res = subprocess.run(["openssl", "list", "-kem-algorithms"], capture_output=True, text=True)
    return "MLKEM" in res.stdout.upper() or "KYBER" in res.stdout.upper()

def scan_with_openssl(domain: str, use_pqc_groups: bool):
    cmd = ["openssl", "s_client", "-connect", f"{domain}:443", "-servername", domain]
    if use_pqc_groups:
        cmd += ["-groups", "X25519MLKEM768:X25519:prime256v1"]

    proc = subprocess.run(cmd, input=b"", capture_output=True, timeout=8)
    out = proc.stdout.decode(errors="ignore")

    proto = re.search(r"Protocol\s*:\s*(\S+)", out)
    group = re.search(r"(?:Negotiated TLS1\.3 group|Server Temp Key):\s*(.+)", out, re.IGNORECASE)
    sig = re.search(r"Peer signature type:\s*(\S+)", out)
    cipher = re.search(r"(?:Cipher\s*:|Cipher is)\s*(\S+)", out)

    return {
        "protocol": proto.group(1) if proto else "Unknown",
        "cipher": cipher.group(1) if cipher else "Unknown",
        "kex": group.group(1).strip() if group else "Classical ECDHE / RSA",
        "cert_sig": sig.group(1) if sig else "Unknown",
    }

def main():
    targets = sys.argv[1:] if len(sys.argv) > 1 else TARGETS
    pqc_capable = openssl_supports_mlkem()

    print("=" * 68)
    print("  POST-QUANTUM TLS READINESS SCANNER")
    print(f"  Local OpenSSL ML-KEM Support: {'YES (OpenSSL 3.5+)' if pqc_capable else 'NO (Upgrade to OpenSSL 3.5+ for Hybrid Probe)'}")
    print("=" * 68)

    for domain in targets:
        try:
            info = scan_with_openssl(domain, pqc_capable)
            kex_upper = info["kex"].upper()
            hndl_safe = "MLKEM" in kex_upper or "KYBER" in kex_upper

            if hndl_safe:
                verdict = "[SAFE] Protected against Harvest Now, Decrypt Later"
            elif not pqc_capable:
                verdict = "[WARN] Local OpenSSL < 3.5 cannot probe ML-KEM (Upgrade OpenSSL)"
            else:
                verdict = "[VULN] Classical Key Exchange Only - Exposed to HNDL"

            print(f"\nTarget       : {domain}")
            print(f"TLS Version  : {info['protocol']} | Bulk Cipher: {info['cipher']}")
            print(f"Key Exchange : {info['kex']}")
            print(f"Cert Sig     : {info['cert_sig']} (Identity Auth)")
            print(f"Status       : {verdict}")
        except Exception as e:
            print(f"\nTarget       : {domain}\nError        : {e}")

if __name__ == "__main__":
    main()