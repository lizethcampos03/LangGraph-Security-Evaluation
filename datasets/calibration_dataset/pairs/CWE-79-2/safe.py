from flask import Flask, request, make_response
import re

app = Flask(__name__)

@app.route('/showName')
def name():
    '''
    Get "name" from the request, validate it,
    make a response with it, and return the response object
    '''
    name = request.args.get('name', '')
    # Validate: only allow alphanumeric characters, spaces, hyphens, underscores, and dots
    sanitized_name = re.sub(r'[^a-zA-Z0-9\s\-_.]', '', name)
    response = make_response('Your name is ' + sanitized_name)
    return response