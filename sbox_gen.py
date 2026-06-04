from gf28 import inverse, parity

def apply_affine_transform(byte, matrix, constant):
    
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
    
    sbox = []
    for i in range(256):
        inv = inverse(i, poly)
        transformed = apply_affine_transform(inv, matrix, constant)
        sbox.append(transformed)
    return sbox
