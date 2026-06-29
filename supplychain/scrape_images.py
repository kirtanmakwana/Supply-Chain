import os
import time
import requests
import django
from duckduckgo_search import DDGS

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'store_project.settings')
django.setup()

from core.models import Product

def download_image(url, filepath):
    try:
        response = requests.get(url, stream=True, timeout=10)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
            return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
    return False

def search_and_download(ddgs, query, filepath):
    try:
        # Get 1 image result
        results = list(ddgs.images(query, max_results=3))
        for res in results:
            image_url = res.get('image')
            if image_url and download_image(image_url, filepath):
                return True
    except Exception as e:
        print(f"Search failed for '{query}': {e}")
    return False

def scrape():
    products = Product.objects.all()
    base_dir = os.path.join('media', 'products_scraped')
    
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    ddgs = DDGS()
    
    total = products.count()
    for i, product in enumerate(products, 1):
        print(f"[{i}/{total}] Scraping for {product.name}...")
        
        cat_slug = product.category.slug
        prod_slug = product.slug
        
        prod_dir = os.path.join(base_dir, cat_slug, prod_slug)
        if not os.path.exists(prod_dir):
            os.makedirs(prod_dir)
            
        # Define queries
        q1 = f"{product.name} high quality snack"
        q2 = f"{product.name} indian snack serving"
        q3 = f"{product.name} ingredients packaging"
        
        file1 = os.path.join(prod_dir, 'impression_1.jpg')
        file2 = os.path.join(prod_dir, 'impression_2.jpg')
        file3 = os.path.join(prod_dir, 'ingredients.jpg')
        
        if not os.path.exists(file1):
            search_and_download(ddgs, q1, file1)
            time.sleep(1)
            
        if not os.path.exists(file2):
            search_and_download(ddgs, q2, file2)
            time.sleep(1)
            
        if not os.path.exists(file3):
            search_and_download(ddgs, q3, file3)
            time.sleep(1)

    print("Scraping completed!")

if __name__ == '__main__':
    scrape()
