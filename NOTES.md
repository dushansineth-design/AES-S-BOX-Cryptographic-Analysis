# Project Notes — Mathematically Augmented AES S-Box

**Course:** EC6204 Information Security · Mini-Project
**Group 45:** EG/2022/5393, 5394, 5395, 5398
**Title:** Design and Analysis of a Mathematically Augmented AES S-Box for Enhanced
Resistance Against Linear and Differential Cryptanalysis

> This is a complete plain-English study note. Read top to bottom and you will
> understand both the **algorithm** and **exactly what this project does**.

---

## Table of Contents
1. [The 30-second summary](#1-the-30-second-summary)
2. [Background: AES and the S-Box](#2-background-aes-and-the-s-box)
3. [The math world: GF(2⁸) made simple](#3-the-math-world-gf2⁸-made-simple)
4. [The algorithm: how an S-Box is built](#4-the-algorithm-how-an-s-box-is-built)
5. [A worked example (byte by byte)](#5-a-worked-example-byte-by-byte)
6. [How we measure "good": the 3 metrics](#6-how-we-measure-good-the-3-metrics)
7. [What we changed (the experiment)](#7-what-we-changed-the-experiment)
8. [Results and the key finding](#8-results-and-the-key-finding)
9. [File-by-file guide](#9-file-by-file-guide)
10. [How to run everything](#10-how-to-run-everything)
11. [Viva / interview cheat sheet](#11-viva--interview-cheat-sheet)
12. [Glossary](#12-glossary)

---

## 1. The 30-second summary

AES encryption contains a small lookup table called the **S-Box**. It is the part
that makes AES hard to break. This project:

1. **Builds** the standard AES S-Box from scratch in Python.
2. **Measures** how strong it is using 3 standard cryptographic tests
   (Nonlinearity, SAC, BIC).
3. **Builds a modified S-Box** by changing the underlying math settings.
4. **Compares** the two and **proves** what can and cannot be improved.

**Headline result:**
- AES's **Nonlinearity (112) is already mathematically optimal** — no change can beat it (we prove this).
- But by choosing a different **irreducible polynomial (`0x139`)**, we get a
  **better SAC (0.0469 vs 0.0625)** — a stronger avalanche effect, for free.

---

## 2. Background: AES and the S-Box

### What is AES?
**AES (Advanced Encryption Standard)** is the encryption used almost everywhere —
WhatsApp, online banking, Wi-Fi (WPA2), disk encryption. It turns readable data
into scrambled data using a secret key.

### What is the S-Box?
Inside AES there is a step called **SubBytes**. It uses a fixed table — the
**S-Box (Substitution Box)** — to replace every byte with another byte.

Think of it as a **secret substitution alphabet**:

```
input byte  →  S-Box  →  output byte
   0x00      →         →   0x63
   0x01      →         →   0x7C
   0x53      →         →   0xED
   ...                     ...
```

There are 256 possible input bytes (0–255), so the S-Box has 256 entries.

### Why does the S-Box matter so much?
The S-Box is the **only non-linear part** of AES. "Non-linear" means you cannot
describe it with simple straight-line math. This non-linearity is what stops
attackers from using **linear cryptanalysis** and **differential cryptanalysis**
to recover the key. **A weak S-Box = a weak AES.** That is why studying and
improving it is meaningful.

### Two important properties the S-Box must have
- **Bijective** — every input maps to a *unique* output (no two inputs collide).
  This is required so AES can be *decrypted* (reversed).
- **Strong metrics** — high nonlinearity, good avalanche, good bit independence.

---

## 3. The math world: GF(2⁸) made simple

The S-Box math happens inside a special number system called **GF(2⁸)**
(a "Galois Field" with 256 elements). Don't be scared by the name — here is the
idea:

- Normal numbers: 0, 1, 2, 3, … and we add/multiply the usual way.
- In **GF(2⁸)**, every "number" is a **byte (8 bits)**, so there are exactly
  **256 values** (0–255).
- **Addition** in this world is just **XOR** (bitwise exclusive-or). Example:
  `0x53 ⊕ 0xCA = 0x99`. No carrying.
- **Multiplication** is special: you multiply like polynomials, then **wrap
  around** (reduce) using a fixed rule called the **irreducible polynomial**.

### What is the "irreducible polynomial"?
It is the **rulebook** that keeps multiplication inside the 256-value world.
Standard AES uses:

```
0x11B  =  x⁸ + x⁴ + x³ + x + 1
```

Whenever a multiplication result gets too big (9 bits), we subtract (XOR) this
polynomial to bring it back to 8 bits. Different rulebooks = different (but
equally valid) math worlds. **This project tries other rulebooks.**

> 📌 In code, this is [`gf28.py`](gf28.py): `multiply()` does the special
> multiplication, and `inverse()` finds the "reciprocal" of a byte.

---

## 4. The algorithm: how an S-Box is built

Every S-Box entry is built in **2 steps**:

```
                STEP 1                      STEP 2
 input byte ─► Multiplicative Inverse ─► Affine Transform ─► output byte
              (in GF(2⁸), poly 0x11B)    (matrix + constant 0x63)
```

### Step 1 — Multiplicative Inverse (the strength)
For each input byte `x`, find the byte `y` such that `x × y = 1` in GF(2⁸).
That `y` is the inverse. (Special rule: the inverse of `0` is defined as `0`.)

- **This step provides almost all the cryptographic strength** (the
  nonlinearity). It is what makes the S-Box hard to attack.
- In code: `inverse(i, poly)` in [`gf28.py`](gf28.py).

### Step 2 — Affine Transformation (remove patterns)
Take the 8 bits of the inverse and mix them with a fixed **8×8 binary matrix**,
then **XOR a constant** (AES uses `0x63`).

- Purpose: destroy simple algebraic patterns (like fixed points) left by the
  inverse step.
- **Important fact:** this step is *linear*, so it **cannot change the
  nonlinearity**. It only reshuffles bits.
- In code: `apply_affine_transform(byte, matrix, constant)` in
  [`sbox_gen.py`](sbox_gen.py).

The two steps together (per byte, for all 256 bytes) produce the full S-Box —
that is `generate_sbox()` in [`sbox_gen.py`](sbox_gen.py).

---

## 5. A worked example (byte by byte)

Let's trace input **`0x53` (decimal 83)** through the **standard** AES S-Box:

| Stage | Value | Meaning |
|---|---|---|
| Input | `0x53` | the byte we feed in |
| After inverse (poly 0x11B) | `0xCA` | the GF(2⁸) reciprocal of 0x53 |
| After affine (matrix + 0x63) | `0xED` | final S-Box output |

So **S-Box[0x53] = 0xED**, which matches the official AES table in FIPS 197 ✅.

Now the **improved** S-Box (poly `0x139`) for the same input:

| Stage | Value |
|---|---|
| Input | `0x53` |
| After inverse (poly 0x139) | `0xCE` |
| After affine (matrix + 0x63) | `0x91` |

> 👉 You can do this live for *any* byte in the web page
> ([`index.html`](index.html) → "Live Byte Tracer").

---

## 6. How we measure "good": the 3 metrics

We grade each S-Box with 3 standard cryptographic tests. All are in
[`metrics.py`](metrics.py).

### A) Nonlinearity — *higher is better*
- **Plain meaning:** how far the S-Box is from any simple (linear) function.
  The further away, the harder it is to attack with **linear cryptanalysis**.
- **AES value: 112.** This is the maximum achievable for an 8-bit S-Box of this
  type — AES is already optimal here.
- **How it's computed:** using the **Walsh-Hadamard Transform** on every
  non-zero linear combination of the output bits (`calculate_nonlinearity`).

### B) SAC — Strict Avalanche Criterion — *closer to 0 is better*
- **Plain meaning:** if you flip **one input bit**, each **output bit** should
  flip with probability **½ (50%)**. This is the "avalanche effect" — a tiny
  input change causes a big, unpredictable output change.
- We report the **maximum deviation from 0.5**. `0.0` would be perfect.
- AES = `0.0625`. Our improved design = `0.0469` (closer to perfect ✅).
- Code: `calculate_sac`.

### C) BIC — Bit Independence Criterion
- **Plain meaning:** output bits should be **independent** of each other —
  knowing one output bit tells you nothing about another.
- Two flavours:
  - **BIC-Nonlinearity** (`calculate_bic_nl`) — higher is better; AES = 112.
  - **BIC-SAC** (`calculate_bic_sac`) — closer to 0 is better; AES = 0.0625.

### D) Differential Uniformity — *lower is better*  (DDT)
- **Plain meaning:** the single most important measure of **differential
  cryptanalysis** resistance. It is the largest entry in the **Difference
  Distribution Table (DDT)** — for every input difference `a`, count how many
  input pairs give each output difference `b`; the biggest count is the
  differential uniformity.
- **AES = 4** (the optimal value for an 8-bit S-Box). Lower = harder to attack.
- Code: `calculate_differential_uniformity`.

### E) Linearity — *lower is better*  (LAT)
- **Plain meaning:** the most important measure of **linear cryptanalysis**
  resistance. It is the largest absolute value in the **Linear Approximation
  Table (LAT)**.
- **AES = 32.** It is the twin of nonlinearity:  `nonlinearity = 128 − Linearity/2`.
- Code: `calculate_linearity`.

> Together these measure resistance to the two big attack families:
> **linear** cryptanalysis (Nonlinearity ↑ / Linearity ↓) and **differential**
> cryptanalysis (Differential Uniformity ↓, plus SAC/BIC).

---

## 7. What we changed (the experiment)

There are exactly **3 settings** you can tweak when building an S-Box:

| Setting | What it is | Standard AES | Our modified |
|---|---|---|---|
| Irreducible polynomial | the GF(2⁸) "rulebook" | `0x11B` | **`0x139`** |
| Affine matrix | the 8×8 bit-mixer | fixed AES matrix | same AES matrix |
| Additive constant | final XOR value | `0x63` | `0x63` |

**Our strategy:** because the affine step is linear, it cannot improve the
strength — so the only meaningful lever is the **polynomial**. We therefore
**searched all 30 valid degree-8 irreducible polynomials** and measured each one.

This search is the script [`demo_proof.py`](demo_proof.py). It runs:
- **Experiment 1:** all 30 polynomials with the standard affine map.
- **Experiment 2:** 50 random (but valid/invertible) affine maps with the AES polynomial.

---

## 8. Results and the key finding

### Final comparison (from `main.py`)

| Metric | Standard AES | Improved (0x139) | Verdict |
|---|---|---|---|
| Bijective | Yes | Yes | ✅ both valid |
| Nonlinearity (↑) | 112 | 112 | tie (optimal) |
| Linearity / LAT (↓) | 32 | 32 | tie (optimal) |
| Differential Uniformity / DDT (↓) | 4 | 4 | tie (optimal) |
| **SAC max deviation (↓)** | **0.0625** | **0.0469** | ✅ **improved (25% closer to ideal)** |
| BIC-Nonlinearity (↑) | 112 | 112 | tie (optimal) |
| BIC-SAC (↓) | 0.0625 | 0.0625 | tie |

> The improved S-Box keeps the **optimal** linear (Linearity 32) and differential
> (DU 4) resistance — it does **not** trade those away to gain the SAC improvement.

### What the proof showed
- Across **all 30 polynomials** and **50 random affine maps**, the
  **Nonlinearity was ALWAYS 112.** → It is *mathematically invariant*; **AES is
  already optimal and cannot be beaten** on nonlinearity.
- A few polynomials (`0x139`, `0x163`, `0x17B`, `0x187`, `0x19F`) gave a
  **better SAC (0.0469)**. We picked `0x139`.

### Why this happens (the deep reason)
- **Nonlinearity comes from the inverse step.** Affine maps and changing the
  field's polynomial only *relabel* or *linearly remix* the values — operations
  that provably preserve nonlinearity. So 112 never changes.
- **SAC depends on how the inverse interacts with the field structure**, which
  *does* change a little with the polynomial — so SAC can be nudged lower.

### Honest conclusion (use this in the report)
> "We experimentally proved that AES's nonlinearity (112) is optimal and cannot
> be improved by modifying the affine transformation or irreducible polynomial.
> However, by searching the polynomial space we identified `0x139`, which yields
> a strictly better Strict Avalanche Criterion (0.0469 vs 0.0625) while keeping
> all other properties optimal and the S-Box bijective. This is a small but real,
> reproducible improvement at zero performance cost."

---

## 9. File-by-file guide

| File | Purpose |
|---|---|
| [`gf28.py`](gf28.py) | The GF(2⁸) math engine: `multiply()` and `inverse()`. |
| [`sbox_gen.py`](sbox_gen.py) | Builds an S-Box from (polynomial, matrix, constant): `apply_affine_transform()`, `generate_sbox()`. |
| [`metrics.py`](metrics.py) | All metrics: `calculate_nonlinearity`, `calculate_linearity` (LAT), `calculate_differential_uniformity` (DDT), `calculate_sac`, `calculate_bic_nl`, `calculate_bic_sac` (uses `fwht` = Walsh-Hadamard transform). |
| [`main.py`](main.py) | Builds standard + improved S-Boxes and prints the comparison table. |
| [`verify.py`](verify.py) | Self-test: proves the standard S-Box equals the official FIPS-197 table and reproduces all reference metrics. |
| [`demo_proof.py`](demo_proof.py) | The proof: sweeps all 30 polynomials + 50 random affine maps to show nonlinearity is invariant and SAC can improve. |
| [`index.html`](index.html) | Interactive web visualization (system diagram, live byte tracer, score card, bar chart, live proof). Runs offline in any browser. |
| `NOTES.md` | This document. |

---

## 10. How to run everything

**Requirements:** Python 3 (no external libraries needed).

```powershell
# 1. Verify correctness (proves our S-Box == official FIPS-197 table)
python verify.py

# 2. Build both S-Boxes and see the full comparison
python main.py

# 3. Run the proof (sweeps all polynomials + random affine maps)
python demo_proof.py

# 4. Open the interactive visualization
start index.html
```

Expected highlight from `main.py`:
```
Standard AES S-Box:  NL=112  SAC=0.0625  BIC-NL=112
Modified  S-Box:     NL=112  SAC=0.0469  BIC-NL=112   ← SAC improved
```

---

## 11. Viva / interview cheat sheet

**One-line pitch:**
> "We built and graded the AES S-Box, proved its nonlinearity is mathematically
> optimal, and found a polynomial that improves its avalanche property (SAC)."

**If asked "what is an S-Box?"**
> "A 256-entry substitution table — the non-linear heart of AES that resists
> linear and differential attacks."

**If asked "what did you actually change?"**
> "The irreducible polynomial, from 0x11B to 0x139. We kept the affine matrix
> because we proved affine changes can't improve the metrics."

**If asked "why didn't nonlinearity improve?"**
> "Nonlinearity is invariant under affine transformation and field relabeling —
> a known theorem. We confirmed it across 80 variants; all gave 112. AES is
> optimal."

**If asked "is your S-Box still usable in AES?"**
> "Yes — it's bijective (invertible for decryption) and keeps optimal
> nonlinearity. Only the avalanche behaviour got slightly better."

**Live demo moves:**
1. `python main.py` — show the improvement.
2. Open `index.html`, use the **byte tracer** — proves the implementation is real.
3. Click **Run polynomial sweep** — proves the claim on the spot.

---

## 12. Glossary

| Term | Simple meaning |
|---|---|
| **AES** | The standard encryption used worldwide. |
| **S-Box** | A 256-entry substitution table inside AES; its non-linear core. |
| **GF(2⁸)** | A math world of 256 byte-values where add = XOR and multiply uses a special rulebook. |
| **Irreducible polynomial** | The "rulebook" for GF(2⁸) multiplication (AES: 0x11B). |
| **Multiplicative inverse** | The byte that multiplies with `x` to give 1; the strength step. |
| **Affine transformation** | A linear bit-mix (matrix) plus a constant XOR; the pattern-removal step. |
| **Bijective** | One-to-one mapping; required so AES can decrypt. |
| **Nonlinearity** | How far the S-Box is from any linear function (higher = safer). |
| **SAC** | Avalanche: 1 input bit flip should flip each output bit ~50% of the time. |
| **BIC** | Output bits should be independent of one another. |
| **Linear cryptanalysis** | Attack using linear approximations; resisted by high nonlinearity. |
| **Differential cryptanalysis** | Attack using input/output differences; resisted by good SAC/BIC. |
| **Walsh-Hadamard Transform** | A fast math tool used to compute nonlinearity. |
