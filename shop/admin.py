from django.contrib import admin
from django import forms
from django.db.models import Count, Q
from django.utils.html import format_html
from .models import Cake


class BakeryAdminSite(admin.AdminSite):
    site_header = "Smart Bake"
    site_title = "Smart Bake Admin"
    index_title = "Bakery overview"
    index_template = "admin/bakery_index.html"

    def index(self, request, extra_context=None):
        context = dict(extra_context or {})
        if self.has_permission(request) and request.user.has_perm("shop.view_cake"):
            context["cake_stats"] = Cake.objects.aggregate(
                total=Count("id"),
                available=Count("id", filter=Q(available=True)),
                missing_photos=Count("id", filter=Q(image="")),
            )
            context["collection_preview"] = Cake.objects.order_by("name")[:5]
            stats = context["cake_stats"]
            context["photo_completion"] = round(100 * (stats["total"] - stats["missing_photos"]) / stats["total"]) if stats["total"] else 0
        return super().index(request, context)


admin.site.__class__ = BakeryAdminSite
admin.site.site_header = "Smart Bake"
admin.site.site_title = "Smart Bake Admin"
admin.site.index_title = "Bakery overview"
admin.site.index_template = "admin/bakery_index.html"

@admin.register(Cake)
class CakeAdmin(admin.ModelAdmin):
    change_list_template = "admin/shop/cake/change_list.html"
    list_display = ("photo_preview", "name", "price", "available")
    list_display_links = ("photo_preview", "name")
    list_editable = ("price", "available")
    list_filter = ("available",)
    search_fields = ("name", "description")
    list_per_page = 20
    ordering = ("name",)
    readonly_fields = ("photo_preview",)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if field is not None:
            help_texts = {
                "name": "Use a name customers will recognise, such as Chocolate Truffle.",
                "description": "Describe the flavour, filling and size so customers know what to expect.",
                "price": "Enter the selling price in rupees, for example 799.00.",
                "available": "Tick to show this cake in the shop. Untick to hide it without deleting it.",
            }
            field.help_text = help_texts.get(db_field.name, field.help_text)
            if db_field.name == "description":
                field.widget = forms.Textarea(attrs={"rows": 4, "cols": 60})
            if db_field.name == "price":
                field.label = "Price (INR)"
        return field
    fieldsets = (
        ("Cake details", {"fields": ("name", "description")}),
        ("Pricing and visibility", {"fields": ("price", "available"), "description": "Prices are in INR. Available cakes appear in the shop."}),
        ("Product photo", {"fields": ("image", "photo_preview"), "description": "Upload a clear cake photo for the catalogue."}),
    )

    @admin.display(description="Photo")
    def photo_preview(self, obj):
        if obj and obj.image:
            return format_html('<img class="admin-cake-photo" src="{}" alt="{}">', obj.image.url, obj.name)
        return format_html('<span class="photo-empty">{}</span>', "No photo")
