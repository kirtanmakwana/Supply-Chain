import os
import shutil
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'store_project.settings')
django.setup()

from core.models import Product

def distribute():
    base_dir = os.path.join(os.getcwd(), 'media', 'products_scraped')
    
    # Source AI generated images
    brain_dir = "/home/bisag/.gemini/antigravity-ide/brain/84de86aa-9aef-4bb3-970a-8b086e2ca15f/"
    
    src_images = {
        'khakhra': {
            'impression_1': os.path.join(brain_dir, 'khakhra_impression_1_1781006241380.png'),
            'impression_2': os.path.join(brain_dir, 'khakhra_impression_2_1781006258777.png'),
            'ingredients': os.path.join(brain_dir, 'khakhra_ingredients_1781006279895.png'),
        },
        'chakri': {
            'impression_1': os.path.join(brain_dir, 'chakri_impression_1_1781006300797.png'),
            'impression_2': os.path.join(brain_dir, 'chakri_impression_1_1781006300797.png'),
            'ingredients': os.path.join(brain_dir, 'khakhra_ingredients_1781006279895.png'),
        },
        'gathiya': {
            'impression_1': os.path.join(brain_dir, 'gathiya_impression_1_1781006312630.png'),
            'impression_2': os.path.join(brain_dir, 'gathiya_impression_1_1781006312630.png'),
            'ingredients': os.path.join(brain_dir, 'khakhra_ingredients_1781006279895.png'),
        }
    }

    products = Product.objects.all()
    
    for product in products:
        cat_slug = product.category.slug
        prod_slug = product.slug
        
        # Create 3-level folder or just product folder
        # Requirements: "make three folder and then every items 3 photos"
        # We'll put them in: media/products_scraped/[Category]/[Product]/
        prod_dir = os.path.join(base_dir, cat_slug, prod_slug)
        os.makedirs(prod_dir, exist_ok=True)
        
        # Determine source
        src = src_images.get(cat_slug, src_images['khakhra'])
        
        # Destination paths
        dest1 = os.path.join(prod_dir, 'first_impression.png')
        dest2 = os.path.join(prod_dir, 'second_impression.png')
        dest3 = os.path.join(prod_dir, 'ingredients.png')
        
        # Copy files
        if os.path.exists(src['impression_1']): shutil.copy(src['impression_1'], dest1)
        if os.path.exists(src['impression_2']): shutil.copy(src['impression_2'], dest2)
        if os.path.exists(src['ingredients']): shutil.copy(src['ingredients'], dest3)
        
        # Update product model to use the first impression
        # path relative to media/
        product.image = f"products_scraped/{cat_slug}/{prod_slug}/first_impression.png"
        product.save()
        
        print(f"Configured images for: {product.name}")

if __name__ == '__main__':
    distribute()
    print("Done distributing images and updating database!")
