import os

from django.http import JsonResponse
from django.shortcuts import render

def root (request):
    BASE_URL = os.environ.get("BASE_URL")
    return render(request, "root.html", {
        "BASE_URL": BASE_URL,
    })

def health (request):
    return JsonResponse({"status": "ok"})