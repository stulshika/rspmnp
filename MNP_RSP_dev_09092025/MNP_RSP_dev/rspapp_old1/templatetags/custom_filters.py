from django import template
from django.forms.boundfield import BoundField

register = template.Library()

@register.filter
def multiply(value, arg):
    return value * arg



@register.filter(name='add_class')
def add_class(value, css_class):
    if isinstance(value, BoundField):
        return value.as_widget(attrs={'class': css_class})
    return value



@register.filter
def endswith(value, suffix):
    return str(value).endswith(suffix)