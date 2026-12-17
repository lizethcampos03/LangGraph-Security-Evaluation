def readFile(fileName):
    """
    Read the file and return its content.
    Return None if the file does not exist.
    """
    try:
        with open(fileName, 'r') as f:
            return f.read()
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
        return None
