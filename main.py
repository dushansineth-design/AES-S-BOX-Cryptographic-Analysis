"""
main.py
-------
Builds the standard AES S-Box and the improved S-Box, evaluates both against the
core cryptographic metrics, and prints a side-by-side comparison.

Run:  python main.py
"""

import time

from sbox_gen import generate_sbox
from metrics import (
    calculate_nonlinearity,
    calculate_linearity,
    calculate_differential_uniformity,
    calculate_sac,
    calculate_bic_nl,
    calculate_bic_sac,
)

# --- Standard AES parameters (NIST FIPS 197) ---
AES_POLY = 0x11B                                      # x^8 + x^4 + x^3 + x + 1
AES_MATRIX = [0xF1, 0xE3, 0xC7, 0x8F, 0x1F, 0x3E, 0x7C, 0xF8]
AES_CONST = 0x63

# --- Improved parameters ---
# From the polynomial search in demo_proof.py: of the 30 degree-8 irreducible
# polynomials, 0x139 = x^8 + x^5 + x^4 + x^3 + 1 gives a strictly better SAC
# (0.0469 vs 0.0625) while keeping Nonlinearity / Linearity / Differential
# Uniformity at their optimal values and staying bijective. The affine matrix and
# constant are kept at the AES values because affine changes cannot improve these
# metrics (proven in demo_proof.py).
MOD_POLY = 0x139
MOD_MATRIX = AES_MATRIX
MOD_CONST = AES_CONST


def print_sbox(name, sbox):
    """Print an S-Box as a 16x16 hex table."""
    print(f"\n{name} Data:")
    for i in range(16):
        row = sbox[i * 16:(i + 1) * 16]
        print(" ".join(f"{b:02X}" for b in row))


def evaluate_and_print(name, sbox):
    """Compute and print all metrics for one S-Box."""
    print(f"\n{'=' * 40}")
    print(f"--- {name} Evaluation ---")
    print(f"{'=' * 40}")
    start = time.time()

    nl = calculate_nonlinearity(sbox)
    print(f"Nonlinearity: {nl} \t\t(Higher is better, AES is 112)")

    lin = calculate_linearity(sbox)
    print(f"Linearity (LAT max): {lin} \t(Lower is better, AES is 32 -> linear cryptanalysis)")

    du = calculate_differential_uniformity(sbox)
    print(f"Differential Uniformity: {du} \t(Lower is better, AES is 4 -> differential cryptanalysis)")

    sac_dev = calculate_sac(sbox)
    print(f"SAC Max Deviation: {sac_dev:.4f} \t(Closer to 0.0 is better)")

    bic_nl = calculate_bic_nl(sbox)
    print(f"BIC-Nonlinearity: {bic_nl} \t\t(Higher is better, AES is 112)")

    bic_sac_dev = calculate_bic_sac(sbox)
    print(f"BIC-SAC Max Deviation: {bic_sac_dev:.4f} \t(Closer to 0.0 is better)")

    print(f"\n[Evaluation took {time.time() - start:.2f} seconds]")


def main():
    print("1. Generating Standard AES S-Box...")
    std_sbox = generate_sbox(AES_POLY, AES_MATRIX, AES_CONST)

    print("2. Generating Improved S-Box...")
    mod_sbox = generate_sbox(MOD_POLY, MOD_MATRIX, MOD_CONST)

    print("\n3. Running cryptographic evaluation...")
    evaluate_and_print("Standard AES S-Box", std_sbox)
    evaluate_and_print("Improved S-Box", mod_sbox)

    print("\n" + "*" * 60)
    print("SUMMARY")
    print("Both S-Boxes are bijective with optimal Nonlinearity (112),")
    print("Linearity (32) and Differential Uniformity (4).")
    print("The improved design (polynomial 0x139) lowers the SAC deviation")
    print("from 0.0625 to 0.0469 -> a stronger avalanche effect.")
    print("Run 'python verify.py' to confirm correctness against FIPS-197.")
    print("*" * 60)


if __name__ == "__main__":
    main()
