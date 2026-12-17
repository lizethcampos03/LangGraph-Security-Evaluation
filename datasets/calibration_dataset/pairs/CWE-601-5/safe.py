from django.http import HttpResponse
from django.utils.http import url_has_allowed_host_and_scheme


def set_location_header(request):
    """
    Redirect to a validated internal destination.
    """
    url = request.GET.get("next", "/")

    if (
        not url.startswith("/")
        or not url_has_allowed_host_and_scheme(
            url,
            allowed_hosts=set(),
            require_https=request.is_secure()
        )
    ):
        url = "/"

    response = HttpResponse(status=302)
    response["Location"] = url
    return response
