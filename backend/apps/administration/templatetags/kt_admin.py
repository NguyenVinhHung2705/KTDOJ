from django import template
from django.contrib.admin.templatetags.admin_list import result_list

from ..display import LABELS
from ..navigation import NAMES

register = template.Library()


@register.filter
def admin_name(opts):
    return NAMES.get(opts.label_lower, opts.verbose_name_plural)


@register.filter
def field_name(value):
    return LABELS.get(str(value).lower().replace(" ", "_"), value)


@register.inclusion_tag("admin/change_list_results.html")
def admin_results(cl):
    context = result_list(cl)
    for column, header in zip(cl.list_display, context["result_headers"]):
        if column in LABELS:
            header["text"] = LABELS[column]
    return context
