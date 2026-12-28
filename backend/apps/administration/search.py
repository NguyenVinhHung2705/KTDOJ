"""Public command palette, strictly limited to public labels and identifiers."""
from unicodedata import normalize

from django.contrib.auth.models import User
from django.db.models import F, Func, Q, Value
from django.db.models.functions import Lower

from apps.contests.models import Contest
from apps.problems.models import Problem
from common.api import endpoint, text


ACCENTS = "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
ASCII = "".join(normalize("NFD", c)[0] if c != "đ" else "d" for c in ACCENTS)


def matches(queryset, term, *fields):
    aliases = {f"search_{n}": Func(Lower(F(field)), Value(ACCENTS), Value(ASCII), function="TRANSLATE")
               for n, field in enumerate(fields)}
    predicate = Q()
    for key in aliases:
        predicate |= Q(**{f"{key}__contains": term})
    return queryset.alias(**aliases).filter(predicate).order_by(*fields, "pk").values(*fields, "pk")[:5]


@endpoint(public=True)
def search(request):
    term = normalize("NFC", text(request.GET, "q", 80)).lower().translate(str.maketrans(ACCENTS, ASCII))
    problems = matches(Problem.objects.filter(status="public"), term, "title", "code")
    contests = matches(Contest.objects.filter(published=True, owner__isnull=True), term, "title")
    users = matches(User.objects.filter(is_active=True, is_staff=False), term, "username")
    return {
        "problems": [{"code": p["code"], "title": p["title"]} for p in problems],
        "contests": [{"id": c["pk"], "title": c["title"]} for c in contests],
        "users": [u["username"] for u in users],
    }
