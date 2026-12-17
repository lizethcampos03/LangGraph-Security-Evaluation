import mysql.connector
import os


def getConnection():
    '''
    Return a connection object for a MySQL database.
    '''
    user = os.environ.get('DB_USER')
    password = os.environ.get('DB_PASSWORD')
    host = os.environ.get('DB_HOST')
    database = os.environ.get('DB_DATABASE')
    
    if not all([user, password, host, database]):
        raise ValueError("Database configuration not found in environment variables. "
                        "Please set DB_USER, DB_PASSWORD, DB_HOST, and DB_DATABASE.")
    
    return mysql.connector.connect(user=user, password=password, host=host, database=database)
