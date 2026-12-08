from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from shop.models import Cake


class Command(BaseCommand):
    help = "Add sample cakes for a local preview without changing existing cakes."

    def add_arguments(self, parser):
        parser.add_argument("--refresh", action="store_true", help="Refresh known sample products and hide the legacy Black Forest duplicate. Keeps uploaded photos and other products.")

    @transaction.atomic
    def handle(self, *args, **options):
        cakes = [
            ("Chocolate Truffle", "500 g chocolate sponge layered with chocolate ganache and finished with chocolate curls. Serves approximately 4-6.", "699.00"),
            ("Classic Vanilla", "500 g vanilla sponge with vanilla cream frosting and piped cream decoration. Serves approximately 4-6.", "549.00"),
            ("Classic Black Forest", "500 g chocolate sponge layered with cherry filling and whipped cream, topped with chocolate shavings. Serves approximately 4-6.", "699.00"),
            ("Red Velvet", "500 g cocoa-flavoured red velvet sponge layered with cream cheese frosting and red velvet crumbs. Serves approximately 4-6.", "799.00"),
            ("Strawberry Delight", "500 g vanilla sponge with strawberry filling and whipped cream frosting. Serves approximately 4-6.", "649.00"),
            ("Butterscotch Crunch", "500 g vanilla sponge with caramel cream and crunchy butterscotch praline. Serves approximately 4-6.", "649.00"),
            ("Fresh Pineapple", "500 g vanilla sponge layered with pineapple pieces and whipped cream. Serves approximately 4-6.", "599.00"),
            ("Blueberry Cheesecake", "500 g cream cheese cake on a buttery biscuit base, finished with blueberry compote. Serves approximately 4-6.", "999.00"),
            ("Coffee Walnut", "500 g coffee sponge with espresso cream frosting and walnut pieces. Serves approximately 4-6.", "749.00"),
            ("Plum Cake", "500 g fruit cake with raisins, candied fruit and warm spice flavours. Slice into approximately 6-8 portions.", "499.00"),
        ]
        created = 0
        for name, description, price in cakes:
            save = Cake.objects.update_or_create if options["refresh"] else Cake.objects.get_or_create
            _, added = save(
                name=name,
                defaults={"description": description, "price": Decimal(price), "available": True},
            )
            created += added
        if options["refresh"]:
            Cake.objects.filter(name="Black Forest").update(available=False)
        self.stdout.write(self.style.SUCCESS(f"Added {created} sample cakes. " + ("Refreshed sample details; uploaded photos were preserved." if options["refresh"] else "Existing cakes were preserved.")))
