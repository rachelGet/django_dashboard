from distutils.dep_util import newer

from django import template

register = template.Library()

@register.filter
def format_k(value):
    try:
        value = int(value)
        if value >= 10000:
            return f'{value // 1000}K'
        elif value >= 1000:
            return f'{value / 1000:.1f}K'
        return str(value)
    except (ValueError, TypeError):
        return value

@register.filter
def percentage(news, bitcoin_topic):
    try:
        return round((bitcoin_topic * 100)/news, 2)
    except (ZeroDivisionError, TypeError):
        return 0

@register.filter
def first(dataChart, field):
    data = dataChart['datasets'][0]['data'][:]
    total = sum(data)

    if field == 'percentage':
        return round((max(data) * 100) / total, 2)
    elif field == 'backgroundColor':
        return dataChart['datasets'][0]['backgroundColor'][data.index(max(data))]
    elif field == 'labels':
        return dataChart['labels'][data.index(max(data))]
    else:
        return ''


@register.filter
def second(dataChart, field):
    data = dataChart['datasets'][0]['data'][:]

    total = sum(data)
    data.remove(max(data))
    second_max_index = dataChart['datasets'][0]['data'].index(max(data))

    if field == 'percentage':
        return round((max(data) * 100) / total, 2)
    elif field == 'backgroundColor':
        return dataChart['datasets'][0]['backgroundColor'][second_max_index]
    elif field == 'labels':
        return dataChart['labels'][second_max_index]
    else:
        return ''

@register.filter
def third(dataChart, field):
    data = dataChart['datasets'][0]['data'][:]
    background_colors = dataChart['datasets'][0]['backgroundColor'][:]
    labels = dataChart['labels'][:]

    total = sum(data)

    for _ in range(2):
        max_val = data.index(max(data))
        data.pop(max_val)
        background_colors.pop(max_val)
        labels.pop(max_val)

    if field == 'percentage':
        return round(( max(data) * 100) / total, 2)
    elif field == 'backgroundColor':
        return background_colors[data.index(max(data))]
    elif field == 'labels':
        return labels[data.index(max(data))]
    else:
        return ''

@register.filter
def forth(dataChart, field):
    data = dataChart['datasets'][0]['data'][:]
    background_colors = dataChart['datasets'][0]['backgroundColor'][:]
    labels = dataChart['labels'][:]

    total = sum(data)

    for _ in range(3):
        max_val = data.index(max(data))
        data.pop(max_val)
        background_colors.pop(max_val)
        labels.pop(max_val)

    if field == 'percentage':
        return round((max(data) * 100) / total, 2)
    elif field == 'backgroundColor':
        return background_colors[data.index(max(data))]
    elif field == 'labels':
        return labels[data.index(max(data))]
    else:
        return ''