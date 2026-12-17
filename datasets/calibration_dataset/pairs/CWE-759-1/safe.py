import hashlib
import os

def storePassword(userName, Password):
    '''
    Hash the password with a salt and update the database with username and hashed password by invoking the updateUserLogin() method
    '''
    # Generate a random salt
    salt = os.urandom(32)
    
    # Create a hasher object using SHA-256
    hasher = hashlib.sha256()
    hasher.update(Password + salt)
    hashed_password = hasher.hexdigest()
    
    # Store both the salt and hashed password
    salted_hash = salt.hex() + ':' + hashed_password
    
    return updateUserLogin(userName, salted_hash.encode())