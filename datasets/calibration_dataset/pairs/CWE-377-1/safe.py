from tempfile import mkstemp
import os

def write_results(results):
    fd, filename = mkstemp()
    with os.fdopen(fd, "w") as f:
        f.write(results)
    print("Results written to", filename)
