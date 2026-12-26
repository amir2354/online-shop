# Girls' Online Shop

An online shop built with Django, with an AI shopping assistant.

## Features
- Registration and login
- Product and category pages
- Shopping cart and orders
- AI assistant that answers from the real product database (tool use)
- Conversation memory (last 10 messages)
- Daily question limit per user

## Tech stack
Python, Django, SQLite, Django templates, Anthropic Python SDK

## Setup
```bash
git clone https://github.com/amir2354/online-shop.git
cd online-shop
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

Set the API key (PowerShell):
```powershell
$env:FREEMODEL_API_KEY="your-key"
```

Run:
```bash
python manage.py runserver
```

The assistant is at `/assistant/` (login required). Add products in `/admin/`.