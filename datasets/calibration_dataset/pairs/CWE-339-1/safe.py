import os
import secrets

def generateCryptoKey():
    '''
    Generate a random 128 bits by using the seeds from os.urandom().
    '''
    # Use secrets.token_bytes for cryptographically secure random bytes
    seed = secrets.token_bytes(16)  # 16 bytes = 128 bits
    # Convert bytes to integer
    key = int.from_bytes(seed, byteorder='big')
    return key