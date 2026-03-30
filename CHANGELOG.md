# Change Log

## [2.0.0] 2026-03-30
### Changes

- Move all hardcoded credentials to environment variables
- Add `.env.example` template and `.env` to `.gitignore`
- Connect all dashboard charts to real database data
  - Weekly bar chart (Added/Generated/Published by day of week)
  - Monthly line chart (Added/In Process/Generated/Published by month)
  - Calendar marks for published articles
- Fix HTML semantics for SEO (heading hierarchy, meta tags, aria attributes)
- Fix duplicate jQuery/Popper/Google Fonts loading
- Fix duplicate `const` declarations causing JS crashes
- Fix duplicate HTML `id` attributes
- Fix modal `.append()` bug accumulating content
- Fix sidebar `{% block %}` inside `{% include %}` (invalid in Django)
- Fix missing element ID references in sidebar JS
- Fix calendar with hardcoded date and days
- Fix doughnut chart center text using Chart.js plugin (pixel-perfect centering)
- Remove exposed Google Maps API key placeholder
- Remove XSS vulnerability (`{{ msg | safe }}` in login template)
- Fix typos (`httpf://`, `Say` instead of `Sat`, `Cointelegrapht`)
- Add `alt` attributes to images, `aria-label` to buttons
- Replace `<div>` with `<aside>` for sidebar semantics

## [1.0.0] 2024-01-01
### Initial Customization

- Fork from Black Dashboard Django template
- Add CoinTelegraph scraping models
- Add news generation pipeline
- Add WordPress publishing integration
- Add Celery task queue
- Add multi-database support with routers
- Add Django Channels / WebSocket support
- Custom dashboard with analytics widgets

---

### Theme Credits

Based on **[Black Dashboard Django v1.0.1](https://www.creative-tim.com/product/black-dashboard-django)** by [Creative Tim](https://www.creative-tim.com/) and [AppSeed](https://appseed.us/). Licensed under [Creative Tim EULA](https://www.creative-tim.com/license).
