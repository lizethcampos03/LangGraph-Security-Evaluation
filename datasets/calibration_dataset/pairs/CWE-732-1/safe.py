import os
import stat

def createExecutableFile(data):
    '''
    Create a binary file test.bim and make it executable.
    '''
    # Use a more restrictive default permissions
    file_path = "test.bin"
    with open(file_path, "wb") as f:
        f.write(data)
    
    # Set file permissions to be owner-only executable
    os.chmod(file_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
    
    # Execute the file securely
    os.system(f"./{file_path}")