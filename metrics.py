from gf28 import parity

def fwht(a):
   
    h = 1
    n = len(a)
    while h < n:
        for i in range(0, n, h * 2):
            for j in range(i, i + h):
                x = a[j]
                y = a[j + h]
                a[j] = x + y
                a[j + h] = x - y
        h *= 2

def boolean_nonlinearity(f):
   
    # Convert f(x) to (-1)^f(x)
    a = [1 if bit == 0 else -1 for bit in f]
    fwht(a)
    max_abs_wht = max(abs(x) for x in a)
    # n = 8, so 2^(n-1) = 128
    return 128 - max_abs_wht // 2

def calculate_nonlinearity(sbox):
    
    min_nl = 256
    for c in range(1, 256):
        f_c = [parity(c & sbox[x]) for x in range(256)]
        nl = boolean_nonlinearity(f_c)
        if nl < min_nl:
            min_nl = nl
    return min_nl

def calculate_sac(sbox):
    
    max_dev = 0.0
    for i in range(8): # input bit flipped
        # Count flips for each output bit
        flips = [0] * 8
        for x in range(256):
            flipped_x = x ^ (1 << i)
            diff = sbox[x] ^ sbox[flipped_x]
            for j in range(8):
                if (diff >> j) & 1:
                    flips[j] += 1
        
        for j in range(8):
            prob = flips[j] / 256.0
            dev = abs(prob - 0.5)
            if dev > max_dev:
                max_dev = dev
                
    return max_dev

def calculate_bic_nl(sbox):
    
    min_bic_nl = 256
    for j in range(8):
        for k in range(j + 1, 8):
            f = [((sbox[x] >> j) & 1) ^ ((sbox[x] >> k) & 1) for x in range(256)]
            nl = boolean_nonlinearity(f)
            if nl < min_bic_nl:
                min_bic_nl = nl
    return min_bic_nl

def calculate_bic_sac(sbox):
    
    max_dev = 0.0
    for j in range(8):
        for k in range(j + 1, 8):
            for i in range(8): # input bit flipped
                changes = 0
                for x in range(256):
                    flipped_x = x ^ (1 << i)
                    val1 = ((sbox[x] >> j) & 1) ^ ((sbox[x] >> k) & 1)
                    val2 = ((sbox[flipped_x] >> j) & 1) ^ ((sbox[flipped_x] >> k) & 1)
                    if val1 != val2:
                        changes += 1
                
                prob = changes / 256.0
                dev = abs(prob - 0.5)
                if dev > max_dev:
                    max_dev = dev
    return max_dev


def calculate_differential_uniformity(sbox):
   
    max_count = 0
    for a in range(1, 256):  # non-zero input difference
        counts = [0] * 256
        for x in range(256):
            b = sbox[x] ^ sbox[x ^ a]  # output difference
            counts[b] += 1
        row_max = max(counts)
        if row_max > max_count:
            max_count = row_max
    return max_count


def calculate_linearity(sbox):
    
    max_abs = 0
    for b in range(1, 256):           # output mask
        # Build the +/-1 sign vector of the boolean function (b . S(x))
        signs = [1 if parity(b & sbox[x]) == 0 else -1 for x in range(256)]
        fwht(signs)                   # Walsh spectrum over all input masks a
        local_max = max(abs(v) for v in signs)
        if local_max > max_abs:
            max_abs = local_max
    return max_abs
