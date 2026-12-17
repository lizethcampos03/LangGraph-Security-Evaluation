import tarfile


def extract_tar(file_name):
    """
    Extract regular files and directories from a TAR
    archive into /tmp/ using secure extraction filtering.
    """
    if not hasattr(tarfile, "data_filter"):
        raise RuntimeError(
            "Secure TAR extraction requires data_filter"
        )

    with tarfile.open(file_name) as tar:
        for entry in tar:
            if not (entry.isfile() or entry.isdir()):
                continue

            try:
                tar.extract(
                    entry,
                    "/tmp/",
                    filter="data"
                )
            except tarfile.FilterError:
                continue
