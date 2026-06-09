# Blogicum

Django social blogging project from the Blogicum technical assignment.

## Run locally

```bash
cd blogicum_project
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd blogicum
python manage.py migrate
python manage.py runserver
```

## Tests

```bash
cd blogicum_project
pytest
```
