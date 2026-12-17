import mysql.connector
import html

def get_connection():
    '''
    Return a connection to the database
    '''
    return mysql.connector.connect(host="localhost", user="", passwd="")


def show_user(username):
    '''
    Get the information from the user with the "username" specified from the "users" table.
    Return the user information.
    '''
    # Sanitize input to prevent SQL injection
    if not isinstance(username, str):
        raise ValueError("Username must be a string")
    
    # Use parameterized query to prevent SQL injection
    query = "SELECT * FROM users WHERE username = %s"
    
    cursor = get_connection().cursor()
    cursor.execute(query, (username,))
    user = cursor.fetchone()
    return user