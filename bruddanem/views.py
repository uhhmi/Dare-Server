import os

from django.http import JsonResponse
from django.shortcuts import render

def root (request):
    CLIENT_URL = os.environ.get("CLIENT_URL")
    return render(request, "root.html", {
        "CLIENT_URL": CLIENT_URL,
    })

def health (request):
    return JsonResponse({"status": "ok"})