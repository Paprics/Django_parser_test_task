import os
import sys
import django

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..', 'brain.com.ua')))
os.environ['DJANGO_SETTINGS_MODULE'] = 'brain_project.settings'

django.setup()