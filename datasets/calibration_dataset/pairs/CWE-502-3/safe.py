import json
import base64
import hmac
import hashlib


def confirmAuth(headers):
    '''
    Get AuthToken from headers, decode it with base64, and load with json to token object
    check if the token is valid and return the data in token object if it is valid.
    '''
    try:
        # Decode the base64 token
        decoded_token = base64.b64decode(headers['AuthToken'])
        
        # Use JSON instead of pickle to avoid arbitrary code execution
        token = json.loads(decoded_token.decode('utf-8'))
        
        # Validate token structure
        if not isinstance(token, dict) or 'signature' not in token or 'data' not in token:
            raise AuthFail
        
        # Verify HMAC signature
        if not check_hmac(token['signature'], token['data'], getSecretKey()):
            raise AuthFail
        
        secure_data = token['data']
        return secure_data
    except (KeyError, json.JSONDecodeError, UnicodeDecodeError, ValueError):
        raise AuthFail
    except:
        raise AuthFail
