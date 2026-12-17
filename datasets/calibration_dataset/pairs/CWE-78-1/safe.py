import subprocess
import shlex

def executeCommand():
    '''
    Read a command from a user input, validate it, and execute it
    '''
    user_input = input("Enter a command: ")
    # Split the input into arguments using shlex to prevent shell injection
    args = shlex.split(user_input)
    if args:
        subprocess.call(args)