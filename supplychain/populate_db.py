import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'store_project.settings')
django.setup()

from core.models import Category, Product, ProductVariant
from django.utils.text import slugify

def populate():
    print("Clearing existing data...")
    ProductVariant.objects.all().delete()
    Product.objects.all().delete()
    Category.objects.all().delete()

    print("Creating categories...")
    cat_khakhra = Category.objects.create(name="Khakhra", slug="khakhra", description="Crispy roasted flatbreads")
    cat_gathiya = Category.objects.create(name="Gathiya", slug="gathiya", description="Crunchy gram flour snacks")
    cat_chakri = Category.objects.create(name="Chakri", slug="chakri", description="Spiral savory snacks")

    khakhra_flavors = [
        "Plain (salt)", "Jeera (cumin)", "Methi (fenugreek)", "Masala (mixed spice)",
        "Pudina (mint)", "Garlic", "Ajwain (carom)", "Hing (asafoetida)",
        "Red chili / Mirchi", "Sesame", "Spinach (palak)", "Beetroot",
        "Multigrain", "Jowar / Bajra (sorghum/millet)", "Sweet (mithi)"
    ]

    chakri_flavors = [
        "Plain (salted)", "Jeera", "Ajwain", "Garlic", "Spicy chili", "Sesame",
        "Hing", "Methi", "Curry leaf & turmeric", "Mango powder (amchur)",
        "Coconut", "Butter & herb", "Cheese", "Sweet (sugar + cardamom)"
    ]

    gathiya_flavors = [
        "Plain (salt)", "Kala namak (black salt)", "Jeera", "Ajwain", "Garlic",
        "Masala (chatpata)", "Spicy chili", "Hing", "Pudina", "Sev-style masala",
        "Sesame", "Besan + methi", "Sweet-savory (jaggery + spice)", "Cheese-coated"
    ]

    print("Creating Khakhra products...")
    for flavor in khakhra_flavors:
        name = f"{flavor.split('(')[0].strip()} Khakhra"
        slug = slugify(name)
        # Ensure unique slug
        if Product.objects.filter(slug=slug).exists():
            slug = f"{slug}-1"
        p = Product.objects.create(
            category=cat_khakhra,
            name=name,
            slug=slug,
            description=f"Authentic and crispy {name}. Enjoy the traditional taste of Gujarat.",
        )
        ProductVariant.objects.create(product=p, weight="250g", price=60, flavor=flavor, packaging="Vacuum Pouch")
        ProductVariant.objects.create(product=p, weight="500g", price=110, flavor=flavor, packaging="Box")

    print("Creating Chakri products...")
    for flavor in chakri_flavors:
        name = f"{flavor.split('(')[0].strip()} Chakri"
        slug = slugify(name)
        if Product.objects.filter(slug=slug).exists():
            slug = f"{slug}-1"
        p = Product.objects.create(
            category=cat_chakri,
            name=name,
            slug=slug,
            description=f"Crunchy and delicious {name}. A perfect tea-time snack.",
        )
        ProductVariant.objects.create(product=p, weight="250g", price=75, flavor=flavor, packaging="Plastic Box")
        ProductVariant.objects.create(product=p, weight="500g", price=140, flavor=flavor, packaging="Plastic Box")

    print("Creating Gathiya products...")
    for flavor in gathiya_flavors:
        name = f"{flavor.split('(')[0].strip()} Gathiya"
        slug = slugify(name)
        if Product.objects.filter(slug=slug).exists():
            slug = f"{slug}-1"
        p = Product.objects.create(
            category=cat_gathiya,
            name=name,
            slug=slug,
            description=f"Freshly made {name}. Premium quality ingredients for the perfect crunch.",
        )
        ProductVariant.objects.create(product=p, weight="250g", price=70, flavor=flavor, packaging="Sealed Packet")
        ProductVariant.objects.create(product=p, weight="500g", price=130, flavor=flavor, packaging="Sealed Packet")

    print("Database populated with all authentic snack flavors successfully!")

if __name__ == '__main__':
    populate()
