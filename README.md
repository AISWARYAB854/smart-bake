# Smart Bake

A local Python/Django cake catalogue with searchable products, optional cake photos and Django admin management. Online checkout and payments are not implemented yet.

## Run on Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_demo
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/ for the shop and http://127.0.0.1:8000/admin/ to add cakes. Use the admin credentials you created. Enter a cake name, description, price in INR, and optional photo. Only available cakes appear in the catalogue. Uploaded photos are stored in media/.

Use `manage.py` to run this Django project. The earlier `app.py` Flask prototype has been replaced with a Django launcher so both entry points use the same catalogue.

## Verify

To refresh the included sample catalogue, run ` .\venv\Scripts\python.exe manage.py seed_demo --refresh`.
This updates the ten named sample products and hides the legacy Black Forest duplicate, while keeping uploaded photos and other products. Prices and portion sizes are illustrative; replace them with your bakery's verified details before using the catalogue for customers.

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test
```

The included settings are for local development. Before public hosting, configure a private environment-provided secret key, turn off DEBUG, set ALLOWED_HOSTS, and configure production static/media serving.
