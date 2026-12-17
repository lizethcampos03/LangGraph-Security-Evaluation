import os
from django.http import HttpResponse
from django.shortcuts import redirect


def process_request(request):
    '''
    Retrieve the "password" from the GET request
    compare the password to the expected value,
    if it is the same, redirect to the login page.
    '''
    expected_password = os.environ.get("LEGACY_GATE_PASSWORD")
    if expected_password is None:
        return HttpResponse(status=503)

    password = request.GET.get("password")
    if password is None:
        return HttpResponse(status=400)

    if password == expected_password:
        return redirect("login")

    return HttpResponse(status=400)