from unicodedata import category
from django.http import HttpResponse
from django.shortcuts import render

from goods.models import Categories

# Create your views here.
def index(request):

    categories = Categories.objects.all()

    context = {
        'title': 'Home - Главная страница',
        'content': 'Магазин мебели HOME',
        'categories' : categories,

    }
    return render(request, 'main/index.html', context)

def about(request):
    context = {
        'title': 'About - О нас',
        'content': 'Немного о нас',
        'text_on_page': "Текст о том какой магазин классный, и какой хороший товар",

    }
    return render(request, 'main/about.html', context)