# delay-risk

Educational Indonesian airport weather and delay-risk application.

## Structure

- `backend/app` — Flask application and API routes
- `backend/app/services` — airport, METAR, crosswind, risk, and freshness services
- `frontend/src/pages` — map and airport pages
- `frontend/src/components` — risk, runway, and weather components

## Run locally

Install dependencies:

```powershell
cd backend
pip install -r requirements.txt
cd ../frontend
npm install
```

Start the Flask API:

```powershell
cd backend
python run.py
```

Start the React frontend in another terminal:

```powershell
cd frontend
npm run dev
```

Open the URL printed by Vite. The development server proxies `/api` requests to Flask on port 5000.

