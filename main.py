import time
from sbox_gen import generate_sbox
from metrics import calculate_nonlinearity, calculate_sac, calculate_bic_nl, calculate_bic_sac

# --- Standard AES Parameters ---
# Irreducible polynomial: x^8 + x^4 + x^3 + x + 1
AES_POLY = 0x11B 
# Standard Affine Matrix
AES_MATRIX = [
    0xF1, 0xE3, 0xC7, 0x8F, 0x1F, 0x3E, 0x7C, 0xF8
]
# Standard Additive Constant
AES_CONST = 0x63

# --- Modified Parameters ---
# Result of our polynomial search (see demo_proof.py): of the 30 degree-8
# irreducible polynomials, 0x139 = x^8 + x^5 + x^4 + x^3 + 1 gives a STRICTLY
# better SAC (0.0469 vs AES 0.0625) while keeping Nonlinearity and BIC-NL at
# the optimal 112 and staying bijective. Affine matrix/constant are kept at the
# AES values because affine changes cannot improve these metrics.
MOD_POLY = 0x139
MOD_MATRIX = [
    0xF1, 0xE3, 0xC7, 0x8F, 0x1F, 0x3E, 0x7C, 0xF8
]
MOD_CONST = 0x63


def print_sbox(name, sbox):
    print(f"\n{name} Data:")
    for i in range(16):
        row = sbox[i*16 : (i+1)*16]
        print(" ".join(f"{b:02X}" for b in row))

def evaluate_and_print(name, sbox):
    print(f"\n{'='*40}")
    print(f"--- {name} Evaluation ---")
    print(f"{'='*40}")
    start = time.time()
    
    nl = calculate_nonlinearity(sbox)
    print(f"Nonlinearity: {nl} \t\t(Higher is better, AES is 112)")
    
    sac_dev = calculate_sac(sbox)
    print(f"SAC Max Deviation: {sac_dev:.4f} \t(Closer to 0.0 is better)")
    
    bic_nl = calculate_bic_nl(sbox)
    print(f"BIC-Nonlinearity: {bic_nl} \t\t(Higher is better, AES is 112)")
    
    bic_sac_dev = calculate_bic_sac(sbox)
    print(f"BIC-SAC Max Deviation: {bic_sac_dev:.4f} \t(Closer to 0.0 is better)")
    
    end = time.time()
    print(f"\n[Evaluation took {end - start:.2f} seconds]")

def main():
    print("1. Generating Standard AES S-Box...")
    std_sbox = generate_sbox(AES_POLY, AES_MATRIX, AES_CONST)
    
    print("2. Generating Modified S-Box...")
    mod_sbox = generate_sbox(MOD_POLY, MOD_MATRIX, MOD_CONST)
    
    # Optional: Print the actual S-Box tables (uncomment if needed)
    # print_sbox("Standard AES S-Box", std_sbox)
    # print_sbox("Modified S-Box", mod_sbox)

    print("\n3. Running Cryptographic Evaluation (This may take a few seconds)...")
    evaluate_and_print("Standard AES S-Box", std_sbox)
    evaluate_and_print("Modified S-Box", mod_sbox)
    
    print("\n" + "*"*60)
    print("Project framework is ready.")
    print("You can modify 'MOD_POLY', 'MOD_MATRIX', and 'MOD_CONST'")
    print("at the top of main.py to test your specific mathematical values.")
    print("*"*60)

if __name__ == "__main__":
    main()
