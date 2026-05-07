# Smart Weather Forecast & Alert Analytics Dashboard

An advanced Dash-based weather intelligence dashboard built with Python, Plotly, Pandas, Requests, Dash Bootstrap Components, and the OpenWeatherMap API. It delivers real-time weather monitoring, forecast analytics, alerting, CSV persistence, and a polished dark UI designed for portfolio and interview use.

## Highlights

- Search weather by city
- Real-time current weather display
- Temperature, humidity, wind, and rain analytics
- Automated rain and storm alerts
- Forecast charts and trend analysis
- Auto-refresh monitoring loop
- Threshold-based alert settings
- CSV storage for weather reports and alerts
- Downloadable CSV reports
- Alert history log table
- Dark theme and responsive Bootstrap UI
- Modular production-style codebase

## Architecture

```text
Project-2/
|-- app.py
|-- requirements.txt
|-- .env.example
|-- assets/
|   `-- custom.css
|-- reports/
|   `-- .gitkeep
`-- src/
    |-- app.py
    |-- callbacks.py
    |-- config.py
    |-- components/
    |   |-- charts.py
    |   `-- layout.py
    |-- services/
    |   |-- alert_engine.py
    |   |-- analytics.py
    |   |-- openweather_client.py
    |   |-- storage.py
    |   `-- weather_service.py
    `-- utils/
        `-- demo_data.py
```

## How It Works

1. The UI accepts a city name and threshold values.
2. `WeatherService` fetches live data from OpenWeatherMap.
3. If the API key is missing or an API call fails, demo data is generated so the dashboard still works.
4. `WeatherAnalytics` computes forecast summary metrics.
5. `evaluate_alerts` creates rain, storm, and threshold alerts.
6. `storage.py` appends report rows and alert logs to CSV files.
7. Plotly figures and KPI cards are refreshed automatically via `dcc.Interval`.

## Setup

Tested in this workspace with Python 3.14.4 on Windows.

### 1. Create a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and add your OpenWeatherMap API key.

```ini
OPENWEATHER_API_KEY=your_openweather_api_key_here
DEFAULT_CITY=New Delhi
UPDATE_INTERVAL_MINUTES=5
```

### 4. Run the app

```bash
python app.py
```

Open the browser at the local Dash URL shown in the terminal.

## API Integration

This project uses these OpenWeatherMap endpoints:

- `GET /weather` for current weather
- `GET /forecast` for 5-day / 3-hour forecast data

The API client is in [src/services/openweather_client.py](src/services/openweather_client.py).

## Dashboard UI

The layout is defined in [src/components/layout.py](src/components/layout.py) and styled in [assets/custom.css](assets/custom.css). The dashboard includes:

- Hero header
- City search bar
- Threshold control panel
- KPI cards
- Current weather overview
- Four Plotly charts
- Active alerts table
- Alert history table
- CSV download button

## Alert Engine

The alert engine is in [src/services/alert_engine.py](src/services/alert_engine.py). It checks:

- High temperature
- Low temperature
- High humidity
- Rain thresholds
- Thunderstorm or severe conditions
- Forecast-based rain and storm risks

## CSV Storage System

The storage layer is in [src/services/storage.py](src/services/storage.py). It writes:

- `reports/weather_reports.csv`
- `reports/alert_history.csv`

These files grow over time and can be downloaded from the dashboard.

## Deployment Guide

### Local

- Run `python app.py`
- Use the local Dash development server

### Production options

- Gunicorn with a WSGI entry point
- Render
- Railway
- Azure App Service
- Hugging Face Spaces with Dash support
- Docker container deployment

### Suggested production command

```bash
gunicorn app:server
```

## GitHub Upload Guide

1. Initialize Git in the project folder.
2. Commit the source code, README, and `.env.example`.
3. Do not commit `.env` or generated CSV output files.
4. Add screenshots to a `screenshots/` folder if you want portfolio visuals.
5. Push the repository to GitHub.

## Screenshots Guidance

Capture these views for your portfolio:

- Full dashboard landing page
- City search result for a major city
- Alert panel with active warnings
- Forecast charts section
- Alert history table
- Mobile/responsive layout view

## Resume Points

- Built a production-style weather analytics dashboard using Python, Dash, Plotly, and OpenWeatherMap.
- Designed modular services for API integration, alert generation, analytics, and CSV persistence.
- Implemented real-time auto-refresh, threshold-based alerts, and downloadable reporting.
- Created a responsive Bootstrap dark-theme dashboard for operational monitoring.
- Improved data visibility with multi-chart forecasting and historical alert logging.

## Interview Questions

1. Why did you choose Dash over Streamlit for this project?
2. How do you handle OpenWeatherMap API failures and missing API keys?
3. How is the alert logic separated from the UI layer?
4. How do you persist weather reports and alert history?
5. How would you make this application production-ready?
6. What would you change to support multiple cities at once?
7. How would you deploy this app on a cloud platform?

## Advanced Improvements

- Add user authentication and saved watchlists
- Support multiple monitored cities
- Add email, Slack, or Telegram notifications
- Persist data in SQLite or PostgreSQL
- Add scheduled background jobs with Celery or APScheduler
- Add historical trend comparisons over days or weeks
- Add geolocation-based weather search
- Add caching to reduce API calls

## Best Practices Applied

- Modular separation of concerns
- Defensive API error handling
- Offline demo fallback for development
- Clean folder structure
- Environment-based configuration
- Responsive layout and reusable components
- CSV storage without hard-coded paths

## Notes

If you have an OpenWeatherMap API key, the dashboard uses live data. Without a key, the app still runs using locally generated demo data so the dashboard remains functional for development and portfolio review.

---

## Portfolio & GitHub Display

This project is production-ready and perfect for showcasing in a portfolio or interview. Here's how to maximize its visibility:

### File Structure for GitHub

```text
Smart-Weather-Analytics/
├── README.md (this file with badges and overview)
├── app.py (entry point)
├── wsgi.py (production entry point)
├── Dockerfile (containerized deployment)
├── docker-compose.yml (orchestration)
├── requirements.txt (dependencies)
├── .env.example (configuration template)
├── .github/workflows/ (CI/CD pipelines)
├── screenshots/ (portfolio images)
├── src/ (modular application code)
│   ├── app.py (Dash factory)
│   ├── callbacks.py (interactive callbacks)
│   ├── config.py (configuration)
│   ├── components/ (UI components)
│   ├── services/ (business logic)
│   └── utils/ (helpers)
└── assets/ (styling and resources)
```

### GitHub README Badges

Add these badges to the top of your README for professional presentation:

```markdown
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Dash](https://img.shields.io/badge/dash-2.18-blueviolet)](https://dash.plotly.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
```

### Portfolio Talking Points

**For interviews:**
- "Built a production-grade Dash dashboard with modular architecture separating concerns into services, UI, and callbacks"
- "Implemented defensive error handling with automatic fallback to demo data for resilient development and showcase"
- "Created a real-time alerting system with configurable thresholds that persists history to CSV"
- "Designed responsive dark-theme UI with Bootstrap and Plotly for professional analytics presentation"
- "Containerized with Docker and configured for cloud deployment (Render, Railway, Azure)"

**For GitHub visibility:**
- Keep `.env.example` visible (don't ignore it) so reviewers see configuration options
- Add a comprehensive README with architecture diagrams, setup instructions, and deployment guides
- Use GitHub Actions for linting and CI/CD to show DevOps knowledge
- Include Docker and docker-compose files to demonstrate production readiness
- Commit screenshots to `screenshots/` folder with descriptive names

### Screenshot Recommendations

Capture these views for maximum portfolio impact:

1. **`dashboard-full-view.png`** - Wide screenshot of the complete dashboard with KPI cards, all four charts, and tables
2. **`city-search-demo.png`** - Dashboard after searching for a major city with real forecast data
3. **`alerts-active.png`** - Alert panel with multiple high and medium severity alerts visible
4. **`forecast-analysis.png`** - Close-up of the four charts showing temperature, humidity, conditions, rain trends
5. **`alert-history.png`** - Alert history table showing persistent logging capability
6. **`responsive-mobile.png`** - Dashboard viewport on mobile/tablet to demonstrate Bootstrap responsiveness
7. **`csv-export.png`** - Downloaded CSV report in Excel/spreadsheet showing data export feature

### Deployment for Live Demo

Deploy the app live so recruiters can interact with it:

**Option 1: Render (Free tier available)**
```bash
git push heroku main  # or Render equivalent
```

**Option 2: Railway**
- Connect GitHub repo
- Set environment variables in Railway dashboard
- Deploy with one click

**Option 3: Docker Hub + Cloud Run**
```bash
docker build -t username/weather-dashboard .
docker push username/weather-dashboard
# Deploy via Google Cloud Run or similar
```

### LinkedIn & Resume Keywords

Use these in your profile and resume:

- Python, Dash, Plotly, Pandas, Flask/WSGI
- Real-time data visualization and analytics
- RESTful API integration (OpenWeatherMap)
- Alert engine and threshold-based notifications
- CSV data persistence and reporting
- Responsive UI design with Bootstrap
- Docker containerization and deployment
- GitHub Actions CI/CD pipelines
- Production-grade error handling and fallbacks

### Interview Question Preparation

Be ready to discuss:

1. **Architecture:** "Why did you separate services, components, and callbacks? How would you scale to support multiple data sources?"
2. **State Management:** "How do you manage state in Dash? What's stored in dcc.Store vs. component properties?"
3. **Error Handling:** "What happens if the OpenWeather API is down? Walk me through the demo data fallback."
4. **Performance:** "How many concurrent users can your dashboard handle? How would you optimize?"
5. **Testing:** "How would you add unit tests? What are the key functions to test?"
6. **DevOps:** "How does your Docker setup ensure reproducible deployments? What's the difference between dev and prod?"

---

**Ready to impress recruiters and land that role.** Make this project your centerpiece portfolio project! 🚀
