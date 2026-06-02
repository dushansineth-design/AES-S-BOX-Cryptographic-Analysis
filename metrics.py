def fwht(a):
    """Fast Walsh-Hadamard Transform in-place."""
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
    """
    Computes the nonlinearity of a boolean function 'f'.
    'f' is a list of 256 bits (0 or 1).
    """
    # Convert f(x) to (-1)^f(x)
    a = [1 if bit == 0 else -1 for bit in f]
    fwht(a)
    max_abs_wht = max(abs(x) for x in a)
    # n = 8, so 2^(n-1) = 128
    return 128 - max_abs_wht // 2

def parity(x):
    x ^= x >> 4
    x ^= x >> 2
    x ^= x >> 1
    return x & 1

def calculate_nonlinearity(sbox):
    """
    Computes the minimum nonlinearity of all non-zero linear combinations
    of the component boolean functions of the S-Box.
    """
    min_nl = 256
    for c in range(1, 256):
        f_c = [parity(c & sbox[x]) for x in range(256)]
        nl = boolean_nonlinearity(f_c)
        if nl < min_nl:
            min_nl = nl
    return min_nl

def calculate_sac(sbox):
    """
    Computes the Strict Avalanche Criterion (SAC) of the S-Box.
    Returns the maximum deviation from the ideal probability of 0.5.
    (0.0 means perfect SAC)
    """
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
    """
    Computes the Bit Independence Criterion (BIC) based on Nonlinearity.
    Returns the minimum nonlinearity of f_j ^ f_k for j != k.
    """
    min_bic_nl = 256
    for j in range(8):
        for k in range(j + 1, 8):
            f = [((sbox[x] >> j) & 1) ^ ((sbox[x] >> k) & 1) for x in range(256)]
            nl = boolean_nonlinearity(f)
            if nl < min_bic_nl:
                min_bic_nl = nl
    return min_bic_nl

def calculate_bic_sac(sbox):
    """
    Computes the Bit Independence Criterion (BIC) based on SAC.
    Returns the max deviation from 0.5 for the SAC of f_j ^ f_k for j != k.
    """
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
