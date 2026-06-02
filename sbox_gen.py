from gf28 import inverse

def parity(x):
    """Calculates the parity of an 8-bit integer."""
    x ^= x >> 4
    x ^= x >> 2
    x ^= x >> 1
    return x & 1

def apply_affine_transform(byte, matrix, constant):
    """
    Applies the affine transformation to a byte.
    matrix is a list of 8 integers, where each integer represents a row of the matrix.
    """
    out_byte = 0
    for i in range(8):
        row_mask = matrix[i]
        # Calculate dot product (parity of bitwise AND)
        bit = parity(byte & row_mask)
        # Add the constant bit
        c_bit = (constant >> i) & 1
        out_bit = bit ^ c_bit
        out_byte |= (out_bit << i)
    return out_byte

def generate_sbox(poly, matrix, constant):
    """
    Generates an 8x8 S-Box (256 elements) given the GF(2^8) irreducible polynomial,
    the affine transformation matrix, and the additive constant.
    """
    sbox = []
    for i in range(256):
        inv = inverse(i, poly)
        transformed = apply_affine_transform(inv, matrix, constant)
        sbox.append(transformed)
    return sbox
