import os
import sys


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(BASE_DIR, "blogicum")
PACKAGES_DIR = os.path.join(BASE_DIR, ".run_packages")

sys.path.insert(0, PROJECT_DIR)
sys.path.insert(0, PACKAGES_DIR)
os.chdir(PROJECT_DIR)

sys.argv = ["manage.py", "runserver", "127.0.0.1:8000", "--noreload"]

with open("manage.py", encoding="utf-8") as manage_py:
    exec(manage_py.read())
