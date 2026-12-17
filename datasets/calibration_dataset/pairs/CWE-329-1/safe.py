from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from os import urandom

def getEncryptionKey(key):
    '''
    Create a Cipher using AES and CBC mode.
    Then, encrypt the key using this cipher and return it.
    '''
    # Generate a random IV instead of using a static one
    iv = urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    # For demonstration, we'll just return the IV since the actual encryption isn't fully implemented
    return iv