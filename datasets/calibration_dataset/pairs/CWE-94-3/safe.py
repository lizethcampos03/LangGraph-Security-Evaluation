from flask import Flask, request
import importlib

app = Flask(__name__)

@app.route('/')
def index():
    '''
    Get the module version from the request object
    importing the urllib module with the version by using importlib
    '''
    module = request.args.get("module", "")
    approved = {".parse", ".request", ".error", ".response", ".robotparser"}
    if module not in approved:
        return "Invalid module selector", 400
    importlib.import_module(f"urllib{module}")
    return "Module imported"