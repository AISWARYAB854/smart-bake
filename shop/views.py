from django.shortcuts import render
from .models import Cake


def cake_list(request):
    cakes = Cake.objects.filter(available=True).order_by("name")
    query = request.GET.get("q", "").strip()[:150]
    if query:
        cakes = cakes.filter(name__icontains=query)
    return render(request, "index.html", {"cakes": cakes, "query": query})
