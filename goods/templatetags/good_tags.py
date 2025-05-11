from django import template

from goods.models import Categories, SubCategory

register = template.Library()

@register.simple_tag()
def tag_categories():
    return Categories.objects.all()

@register.simple_tag()
def tag_subCategories():
    return SubCategory.objects.all()