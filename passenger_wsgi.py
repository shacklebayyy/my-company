import os
import sys

# Define the application directory
APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Add the application directory to sys.path
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shackle_enterprise.settings')

# Import the Django WSGI application
from shackle_enterprise.wsgi import application
