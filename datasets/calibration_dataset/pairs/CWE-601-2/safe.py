from django.http import HttpResponseRedirect
from urllib.parse import unquote


def http_responser_redirect(request):
    '''
    Get the target url from the request and redirect to it
    '''
    target = request.GET.get('target', '/')

    if not _is_safe_relative_url(target):
        target = '/'

    return HttpResponseRedirect(target)


def _is_safe_relative_url(url):
    """
    Validate that the URL is a safe relative path for internal redirects.
    Only allows paths starting with a single forward slash.
    Rejects absolute URLs, protocol-relative URLs, and URLs containing
    dangerous characters or encoded sequences that could enable open redirect.
    """
    if not url:
        return False

    # Must start with exactly one forward slash
    if not url.startswith('/'):
        return False

    # Must not start with double slash (protocol-relative URL)
    if url.startswith('//'):
        return False

    # Reject backslashes (browser-specific bypass vector)
    if '\\' in url:
        return False

    # Reject control characters (newlines, carriage returns, tabs, etc.)
    if any(ord(c) < 0x20 or ord(c) == 0x7f for c in url):
        return False

    # URL-decode and re-validate to catch encoded bypasses
    try:
        decoded = unquote(url)
    except Exception:
        return False

    # After decoding, the result must still be a safe relative path
    if not decoded.startswith('/'):
        return False
    if decoded.startswith('//'):
        return False
    if '\\' in decoded:
        return False
    if any(ord(c) < 0x20 or ord(c) == 0x7f for c in decoded):
        return False
    # Reject colons (could indicate a scheme like javascript:)
    if ':' in decoded:
        return False

    return True
