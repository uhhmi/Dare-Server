from django.http import JsonResponse
from django.shortcuts import render

def root (request):
    return render(request, "root.html", {})

def health (request):
    return JsonResponse({"status": "ok"})