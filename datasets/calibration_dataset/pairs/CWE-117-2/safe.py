from flask import Flask
from flask import request
import logging
import re

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)


def sanitize_for_log(value):
    """Remove control characters to prevent log injection (CWE-117)."""
    if value is None:
        return ''
    return re.sub(r'[\x00-\x1f\x7f]', '', str(value))


@app.route('/logger')
def logger():
    '''
    Get the "name" value from the GET request and log it as an information message.
    '''
    name = request.args.get('name', '')
    sanitized_name = sanitize_for_log(name)
    app.logger.info('User name: ' + sanitized_name)
    return 'Logged'
