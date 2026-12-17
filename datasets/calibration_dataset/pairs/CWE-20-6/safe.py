from flask import Flask, redirect, request
from urllib.parse import urlparse

app = Flask(__name__)

ALLOWED_DOMAIN = 'example.com'

def is_valid_redirect_target(target_url):
    """
    Validates if the target URL is safe for redirection.
    Checks URL scheme and ensures the hostname is the allowed domain
    (exact host only).
    """
    try:
        if not isinstance(target_url, str):
            return False

        if target_url != target_url.strip():
            return False

        if any(
            ord(c) < 32 or ord(c) == 127
            for c in target_url
        ):
            return False

        if "\\" in target_url:
            return False

        parsed = urlparse(target_url)

        if parsed.username is not None:
            return False

        if parsed.password is not None:
            return False

        # Accessing port validates its syntax and range.
        port = parsed.port
        # Require HTTPS
        if parsed.scheme != 'https':
            return False
        # Get the hostname (lowercase for comparison)
        hostname = parsed.hostname
        if not hostname:
            return False
        hostname = hostname.lower()
        # Allow exact approved host
        if hostname == ALLOWED_DOMAIN:
            return True
        return False
    except Exception:
        return False

@app.route('/redirect')
def redirectToTarget():
    '''
    Get target URL from request, check if it contains a valid domain, and 
    then redirect to the target URL
    '''
    target = request.args.get('target', '')
    if is_valid_redirect_target(target):
        return redirect(target)
    else:
        return "Invalid target"