from flask import Flask
app = Flask(__name__)

import traceback

def do_computation():
    raise Exception("Secret info")

@app.route('/bad')
def server_bad():
    '''
    Invoke do_computation() within a try-except block,
    return a Response with the computation result.
    '''
    try:
        do_computation()
    except Exception as e:
        # Log the full traceback internally for debugging
        app.logger.error("Computation failed: %s\n%s", str(e), traceback.format_exc())
        # Return a generic error message without exposing internal details
        return "An error occurred during computation"
