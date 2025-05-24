from unicodedata import category
from django.http import HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView

from goods.models import Categories


class IndexView(TemplateView):
    template_name = 'main/index.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'modARa - Главная страница'
        context['content'] =  'Магазин мебели HOME'
        return context


class AboutView(TemplateView):
    template_name = 'main/about.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'modARa - О нас'
        context['content'] =  'Немного о нас'
        context['text_on_page'] =  "Текст о том какой магазин классный, и какой хороший товар"
        return context

# def index(request):

   

#     context = {
#         'title': 'modARa - Главная страница',
#         'content': 'Магазин мебели HOME',

#     }
#     return render(request, 'main/index.html', context)

# def about(request):
#     context = {
#         'title': 'modARa - О нас',
#         'content': 'Немного о нас',
#         'text_on_page': "Текст о том какой магазин классный, и какой хороший товар",

#     }
#     return render(request, 'main/about.html', context)