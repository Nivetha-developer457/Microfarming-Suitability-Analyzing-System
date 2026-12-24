# Plant Recommendation and Health Analysis System

A full-stack mini project that helps users identify plants, analyze growing spaces, detect tomato leaf diseases, save recommendations, and track analysis history. The application combines a React frontend with a Flask API and AI models.

## Features

- User registration and login with JWT authentication
- Personalized plant recommendations based on location, soil, water, sunlight, and experience level
- Growing-space image analysis
- Tomato leaf disease detection using a TensorFlow/Keras CNN
- Lettuce growth prediction and plant-care recommendations
- Saved plants and analysis history
- Admin dashboard for plant, user, and login management
- Symptom-based disease diagnosis and similar-plant suggestions

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Backend | Python, Flask, Flask-SQLAlchemy, JWT |
| Database | MySQL |
| Machine learning | TensorFlow, Keras, scikit-learn, NumPy, Pandas |
| Image handling | Pillow, TensorFlow preprocessing |

## Project Structure

```text
Mini Project  2/
|-- README.md
|-- START_ALL.bat                 # Starts the Flask backend and React frontend
|-- MP-2/
|   |-- backend/
|   |   |-- app.py                # Flask application and API routes
|   |   |-- models.py             # SQLAlchemy database models
|   |   |-- requirements.txt      # Python dependencies
|   |   |-- ai/                   # Disease, recommendation, and prediction modules
|   |   |-- dataset/              # Trained TensorFlow/Keras model files
|   |   |-- database/             # Database model API
|   |   `-- start_backend.bat
|   `-- project/
|       |-- src/                  # React application source
|       |-- public/               # Static assets
|       |-- package.json
|       `-- vite.config.ts        # Vite server and API proxy configuration
|-- instance/
|   `-- micro_farming.db           # Local database artifact, if present
`-- lettuce.jpg                    # Sample image
```

## Prerequisites

- Windows
- Python 3.13 recommended
- Node.js 18 or later
- npm
- MySQL Server and MySQL Workbench or a compatible MySQL client

## 1. Database Setup

The backend uses the MySQL database `plantdb`. Database and signing-key settings are loaded from `MP-2/backend/.env`.

Create the database in MySQL:

```sql
CREATE DATABASE IF NOT EXISTS plantdb;
```

Create a private backend configuration file from the example:

```powershell
Copy-Item "MP-2\backend\.env.example" "MP-2\backend\.env"
notepad "MP-2\backend\.env"
```

Set `DATABASE_URL` to your MySQL connection URL and `SECRET_KEY` to a random value of at least 32 characters. Set `OPENWEATHERMAP_API_KEY` for live weather data. Keep `.env` private; it is excluded by `.gitignore`.

Create the tables after the backend configuration is correct:

```powershell
cd "MP-2\backend"
python init_db.py
```

Optional sample data can be loaded from:

```powershell
python seed_db.py
```

Or use `MP-2/Populate_Plants.sql` and `MP-2/Enable_User_List_Access.sql` with MySQL when appropriate.

## 2. Backend Setup

The project includes setup scripts for Windows.

### Recommended setup

From the project root:

```powershell
cd "MP-2"
.\setup_venv.bat
```

This script creates a Python 3.13 virtual environment and installs the packages from `backend/requirements.txt`.
Create and configure `MP-2/backend/.env` as described above before starting the backend. To create an admin account, also set `ADMIN_EMAIL`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` there before running `create_admin.py`.

### Manual setup

```powershell
cd "MP-2"
py -3.13 -m venv .venv
& ".venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

Start the backend:

```powershell
cd "MP-2\backend"
& "..\.venv\Scripts\python.exe" app.py
```

The API will be available at:

- Backend: `http://localhost:5000`
- Health check: `http://localhost:5000/api/health-check`

An existing backend-local virtual environment can also be started with:

```powershell
cd "MP-2\backend"
.\start_backend.bat
```

## 3. Frontend Setup

Open a second terminal:

```powershell
cd "MP-2\project"
npm install
npm run dev
```

Open `http://localhost:5173`.

Vite proxies requests beginning with `/api` to `http://localhost:5000`, so the frontend and backend can use local development URLs.

## Quick Start on Windows

After the database, backend environment, and frontend dependencies are ready, run from the project root:

```powershell
.\START_ALL.bat
```

This opens separate backend and frontend terminal windows. Keep both running, then open `http://localhost:5173`.

## Trained Models

AI model files are stored in `MP-2/backend/dataset/`:

- `tomato_full_model.keras` - tomato leaf disease classification
- `space_analysis_model.keras` - growing-space analysis

If a model is missing or not loading correctly, replace it with a valid trained `.keras` file in the same location. Training and Colab guides are available in `MP-2/backend/` and `MP-2/`.

## Environment Variables

The backend uses the optional OpenWeatherMap key in `MP-2/backend/.env` for live weather data. Without it, lettuce growth prediction uses its built-in/dataset fallback values.

The frontend supports optional values in `MP-2/project/.env`:

```dotenv
VITE_WEATHER_API_KEY=your_openweathermap_api_key
VITE_WEATHERAPI_KEY=your_weatherapi_key
VITE_GEOCODING_API_KEY=your_geocoding_api_key
```

Some environment variables may be optional; the frontend can fall back to mock or limited weather data where implemented.

Before publishing or sharing the repository:

- Never commit `.env` files, API keys, database passwords, or generated local databases
- Use a unique `SECRET_KEY` and your own database credentials
- Set admin account values in the backend `.env` only when running `create_admin.py`

## Main API Groups

| Area | Example routes |
|---|---|
| Authentication | `/api/register`, `/api/login` |
| Preferences | `/api/user/preferences` |
| Plant CRUD | `/api/plants` |
| Recommendations | `/api/recommend` |
| Plant health | `/api/analyze-plant`, `/api/debug/analyze-plant` |
| Space analysis | `/api/ai/analyze-space`, `/api/ai/validate-space-image` |
| Care and symptoms | `/api/ai/care-advice`, `/api/ai/diagnose-symptoms` |
| Growth prediction | `/api/ai/lettuce-growth` |
| Saved plants | `/api/save-plant`, `/api/saved-plants` |
| Admin | `/api/admin/users`, `/api/admin/user-logins`, `/api/admin/user-sessions` |
| Health | `/api/health-check` |

## Running Checks

Backend:

```powershell
cd "MP-2\backend"
python test_api.py
python verify_model.py
```

Frontend:

```powershell
cd "MP-2\project"
npm run typecheck
npm run lint
npm run build
```

## Troubleshooting

### MySQL connection fails

- Confirm MySQL is running
- Confirm database `plantdb` exists
- Verify `DATABASE_URL` in `MP-2/backend/.env`
- Ensure `mysql-connector-python` is installed

### Backend will not start

- Activate the virtual environment
- Install `backend/requirements.txt`
- Confirm a supported TensorFlow/Python environment
- Confirm model files exist in `MP-2/backend/dataset/`

### Frontend cannot call the API

- Start the Flask server on port `5000`
- Start Vite on port `5173`
- Open `http://localhost:5173`, not a direct `file://` page
- Check `MP-2/project/vite.config.ts`

### Port already in use

```powershell
netstat -ano | findstr :5000
netstat -ano | findstr :5173
```

Stop the process that owns the port with Task Manager or PowerShell, then restart the service.

## Useful Guides

- [Complete Setup Guide](MP-2/COMPLETE_SETUP_GUIDE.md)
- [Quick Reference](MP-2/QUICK_REFERENCE.md)
- [Backend Training Guide](MP-2/backend/COLAB_TRAINING_GUIDE.md)
- Frontend scripts are listed in [project/package.json](MP-2/project/package.json).

## License

This project is intended for educational and demonstration purposes.
