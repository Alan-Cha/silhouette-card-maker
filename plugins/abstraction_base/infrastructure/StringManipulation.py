from re import compile


# Windows does not accept these characters in a file name.
# macOS and Linux do not accept '/'.
INVALID_FILE_NAME_CHARACTERS = compile(r'[<>:"/\\|?*\x00-\x1f]')


def clean_file_name(name: str) -> str:
    """Remove filename-forbidden characters while keeping all other characters."""
    return INVALID_FILE_NAME_CHARACTERS.sub('', name)
