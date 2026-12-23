from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
# def index(render):
#     return HttpResponse("hello, World")

def index(request):
    return render(request, "login/index.html")

def login(request):
    return render(request, "login/index.html")