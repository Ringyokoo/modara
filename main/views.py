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
        context['content'] =  'Магазин одежды modARa'
        context['text_on_page'] = "Добро пожаловать в modARa — будущее моды уже здесь!"
        context['text_on_page_2'] = "В нашем магазине каждая вещь — это не просто предмет гардероба, а часть вашего уникального стиля. Хотите примерить понравившуюся куртку или платье, не выходя из дома? Теперь это возможно с дополненной реальностью (AR)!"
        context['text_on_page_3'] = "modARa — это мода, которая подстраивается под вас. Начните шопинг с волшебства технологий!"
        context['text_on_page_4'] = "✨ Примерьте будущее уже сегодня."
        return context


class AboutView(TemplateView):
    template_name = 'main/about.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'modARa - О нас'
        context['content'] =  'Немного о нас'
        context['text_on_page'] = """
<p><strong>modARa — это инновационный магазин одежды, где технологии встречаются с модой.</strong></p>
<p>Мы создали пространство, где вы можете не просто купить стильную вещь, но и «примерить» её с помощью дополненной реальности (AR), чтобы увидеть, как она выглядит на вас, ещё до заказа.</p>  
<p>Наша миссия — сделать шопинг удобным, быстрым и вдохновляющим. Мы тщательно отбираем коллекции, сочетая тренды, качество и комфорт, а наши технологичные решения помогают вам принимать решения уверенно.</p>  
<p>modARa — это не просто магазин. Это новый взгляд на fashion-ритейл.</p>  
<p><em>Присоединяйтесь к будущему моды!</em></p>
"""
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