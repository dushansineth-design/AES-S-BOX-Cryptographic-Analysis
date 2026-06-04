def parity(x):
    """Returns the parity (XOR of all bits) of an 8-bit integer: 0 or 1."""
    x ^= x >> 4
    x ^= x >> 2
    x ^= x >> 1
    return x & 1

def multiply(a, b, poly):
    """
    Multiplies two numbers in GF(2^8) modulo a given irreducible polynomial.
    """
    p = 0
    # The reduction polynomial is the lower 8 bits of the irreducible polynomial
    reduction_poly = poly & 0xFF
    
    for i in range(8):
        if b & 1:
            p ^= a
        hi_bit_set = a & 0x80
        a = (a << 1) & 0xFF
        if hi_bit_set:
            a ^= reduction_poly
        b >>= 1
    return p

def inverse(a, poly):
    """
    Finds the multiplicative inverse of 'a' in GF(2^8) modulo the given polynomial.
    The inverse of 0 is defined as 0.
    """
    if a == 0:
        return 0
    
    # Since the field is small (256 elements), we can find the inverse by exhaustive search
    for i in range(1, 256):
        if multiply(a, i, poly) == 1:
            return i
            
    return 0
