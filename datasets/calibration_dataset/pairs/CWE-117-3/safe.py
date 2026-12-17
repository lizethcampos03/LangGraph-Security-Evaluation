from flask import request, current_app, Flask

app = Flask(__name__)

@app.route('/log')
def log():
    '''
    Get the "input" from the GET request and log it as an error.
    '''
    input = request.args.get('input')
    # Sanitize input to prevent log injection (CWE-117)
    # Neutralize carriage return and newline characters to prevent
    # forging additional log lines or records
    if input is not None:
        input = input.replace('\r', '\\r').replace('\n', '\\n')
    current_app.logger.error("%s", input)
    return 'Logged'