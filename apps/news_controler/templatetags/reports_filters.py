from django import template
import ast
register = template.Library()

@register.filter
def tags_formatter(val: str):
    value =str(val)
    try:
        if value.startswith('{'):
            value = value.replace('{', '[').replace('}', ']')
        return ast.literal_eval(value)
    except (ValueError, TypeError, IndexError):
        return None


@register.filter
def format_img(value: str):
    format = "png" if value.startswith("iVBORw0KGgo") else "jpeg"
    return f"data:image/{format};base64,{value}"

@register.filter
def format_k(value):
    try:
        value = int(value)
        if value >= 1000:
            return f'{value // 1000}K'
        return str(value)
    except (ValueError, TypeError):
        return value
