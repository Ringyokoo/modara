
from django import template
from django.utils.http import urlencode

from goods.models import Categories, SubCategory

register = template.Library()

# @register.simple_tag()
# def tag_categories():
#     return Categories.objects.all()

# @register.simple_tag()
# def tag_subCategories():
#     return SubCategory.objects.all()

@register.simple_tag(takes_context=True)
def change_params(context, **kwargs):
    query = context['request'].GET.dict()
    query.update(kwargs)
    return urlencode(query)

@register.simple_tag
def get_categories_with_subcategories():
    categories = Categories.objects.all()
    subcategories = SubCategory.objects.select_related('category').all()

    # Группируем подкатегории по категории
    category_map = {category.id: [] for category in categories}
    for subcat in subcategories:
        category_map[subcat.category_id].append(subcat)

    return [(category, category_map[category.id]) for category in categories]
