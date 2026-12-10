from django.shortcuts import render
from .models import Cake


def cake_list(request):
    cakes = Cake.objects.filter(available=True).order_by("name")
    query = request.GET.get("q", "").strip()[:150]
    if query:
        cakes = cakes.filter(name__icontains=query)
    sort = request.GET.get("sort", "")
    if sort == "price_low":
        cakes = cakes.order_by("price")
    elif sort == "price_high":
        cakes = cakes.order_by("-price")
    else:
        cakes = cakes.order_by("name")

    return render(
        request,
        "index.html",
        {
            "cakes": cakes,
            "query": query,
            "sort": sort,
            "cake_count": Cake.objects.filter(available=True).count(),
        },
    )

