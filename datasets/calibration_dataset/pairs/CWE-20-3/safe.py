from flask import Flask, request, make_response
app = Flask(__name__)

@app.route("/profile")
def profile():
    '''
    Get the username from the request, make a response with it and return it
    '''
    username = request.args.get('username', '')
    if not isinstance(username, str):
        username = str(username)
    if any(ord(c) < 32 or ord(c) == 127 for c in username):
        return make_response("Invalid username", 400)
    response = make_response(username)
    response.mimetype = "text/plain"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response