from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """返回字典中指定 key 的值"""
    return dictionary.get(key)
