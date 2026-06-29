"""
ASGI config for store_project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'store_project.settings')

from pathlib import Path
try:
    from dotenv import load_dotenv
    current_path = Path(__file__).resolve().parent.parent
    load_dotenv(current_path / '.env')
    load_dotenv(current_path.parent / '.env')
except ImportError:
    pass

application = get_asgi_application()
