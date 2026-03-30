# BackOffice Dashboard

A Django-based back-office dashboard for managing crypto news scraping, processing, and publishing workflows. Built to monitor data pipelines from CoinTelegraph and other sources, track news generation, and publish content to WordPress.

## Features

- Real-time dashboard with interactive charts (Chart.js)
- News scraping pipeline monitoring (CoinTelegraph)
- Automated news generation and publishing to WordPress
- Weekly and monthly analytics with live data
- Calendar view with publication tracking
- Error reporting system with AJAX modals
- Celery task queue for async processing
- Multi-database support (PostgreSQL)
- WebSocket support via Django Channels

## Tech Stack

- **Backend**: Django 4.x, Django Channels, Celery
- **Database**: PostgreSQL (multi-database with routers)
- **Cache/Broker**: Redis
- **Frontend**: Bootstrap 4, Chart.js, jQuery
- **Task Queue**: Celery + Redis
- **Server**: Daphne (ASGI)

## Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL
- Redis

### Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd backoffice-cv

# Create virtual environment
virtualenv env
source env/bin/activate
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your database credentials and settings

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start the app
python manage.py runserver
```

The app runs at `http://127.0.0.1:8000/`.

### Environment Variables

All sensitive configuration is managed via the `.env` file. See `.env.example` for the full list of required variables:

- `SECRET_KEY` - Django secret key
- `DB_*` - Default database connection
- `DB_CT_*` - CoinTelegraph scraping database connection
- `CELERY_BROKER_URL` - Redis broker for Celery
- `REDIS_HOST` / `REDIS_PORT` - Redis connection for Channels
- `URL_WPSERVER` - WordPress API endpoint for publishing

## Project Structure

```
backoffice-cv/
|-- core/                          # Django project configuration
|   |-- settings.py                # Main settings (reads from .env)
|   |-- urls.py                    # Root URL configuration
|   |-- celery.py                  # Celery app configuration
|   |-- asgi.py                    # ASGI application
|
|-- apps/
|   |-- home/                      # Dashboard views and index page
|   |-- authentication/            # Login and registration
|   |-- error_form/                # Error reporting system
|   |-- news_controler/            # News generation and publishing
|   |-- scraping_cointelegraph/    # CoinTelegraph scraping models
|   |-- scraping_coinnews/         # CoinNews scraping models
|   |-- static/                    # CSS, JS, images
|   |-- templates/                 # Django templates
|       |-- layouts/               # Base templates
|       |-- includes/              # Reusable components
|       |-- home/                  # Dashboard pages
|       |-- accounts/              # Auth pages
|
|-- .env.example                   # Environment variables template
|-- manage.py                      # Django management script
|-- requirements.txt               # Python dependencies
```

## License

This project is licensed under the MIT License - see [LICENSE.md](LICENSE.md) for details.

---

### Theme Credits

The UI theme used in this project is based on **[Black Dashboard](https://www.creative-tim.com/product/black-dashboard)** by [Creative Tim](https://www.creative-tim.com/). The original Django integration was provided by [AppSeed](https://appseed.us/).

- Original product: [Black Dashboard Django](https://www.creative-tim.com/product/black-dashboard-django)
- Design: [Creative Tim](https://www.creative-tim.com/) - Copyright 2019-present
- Django boilerplate: [AppSeed](https://appseed.us/)
- License: [Creative Tim EULA](https://www.creative-tim.com/license)
