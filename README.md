# CST1510 COVID-19 Data App

A Streamlit application for exploring country-level COVID-19 statistics. Users can register and sign in, search and manage country records, view filtered charts, and ask an AI assistant questions about a compact summary of the data.

**Data source:** [disease.sh COVID-19 Countries API](https://disease.sh/docs/#/COVID-19%3A%20Countries/get_v3_covid_19_countries). The app fetches a snapshot when `fetch_data.py` runs; the API values can change over time.

## Features

- Account registration and login with bcrypt password hashing.
- Username checks use a regular expression; new passwords must include upper and lowercase letters, a number and a symbol.
- Optional two-step sign-in with time-based codes generated and verified by PyOTP.
- SQLite storage for users and country records.
- Search, sort, add, edit and delete country records.
- Dashboard metrics, category counts, charts and a country location map with filters.
- Consistent page headings, simple sign-in guidance, quick links, downloadable search results and clear record selection tools.
- Optional AI chat that receives summary statistics, grouped totals and averages, five sample rows and recent conversation messages.
- API keys read from the `AI_API_KEY` environment variable or Streamlit secrets.

## Tech stack

Python, Streamlit, pandas, SQLite, bcrypt, PyOTP, requests and the OpenAI Python client. The AI helper supports Groq and OpenAI compatible chat APIs. Groq is the default provider; model IDs are set in `app_model/ai.py` and may need updating as providers change their catalogues.

## Set up and run

Use Python 3.11 or newer. From the project folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

`fetch_data.py` downloads and cleans the country data into `DATA/raw.csv`. `load_data.py` replaces the SQLite `records` table with the rows from that CSV. The SQLite file is local and ignored by Git. On first startup, the app seeds a new database from the bundled CSV, so a fresh Streamlit Community Cloud instance has country records without committing the database file.

Open the local Streamlit address shown in the terminal. Register an account on the home page, then use the Data, Dashboard and Manage pages. The AI page is optional; the rest of the app works without an AI key.

## Configure the AI assistant

1. Create an API key with Groq or OpenAI.
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
3. Replace the example value with the key:

   ```toml
   AI_API_KEY = "your-real-key"
   ```

4. Keep `secrets.toml` private. It is listed in `.gitignore`. You can also set `AI_API_KEY` as an environment variable; the environment variable takes priority.
5. To use OpenAI instead of the default Groq provider, set `AI_PROVIDER=openai` in the environment and update the model ID in `app_model/ai.py` if needed. Otherwise leave the provider as `groq`.

The AI receives summary statistics, grouped totals and averages for small categories such as continents, the first five records and recent chat messages. It does not receive the full database. Do not put confidential data in the project or send it to an external AI provider.

## Project structure

```text
CST1510_CW2/
├── .devcontainer/
│   └── devcontainer.json     # Development container setup
├── app_model/
│   ├── ai.py                 # AI provider client, data summary and chat request
│   ├── db.py                 # SQLite connection
│   ├── records.py            # Data loading, search and CRUD helpers
│   ├── schema.py             # User table definition
│   ├── session.py            # Login state and page protection
│   ├── ui.py                 # Shared page headings and account navigation
│   └── users.py              # Registration, bcrypt and login
├── pages/
│   ├── 1_Data.py             # Search and sort records
│   ├── 2_Dashboard.py        # Filtered metrics and charts
│   ├── 3_Manage.py           # Add, edit and delete records
│   ├── 4_Ask_AI.py           # AI chat page
│   └── 5_Security.py         # Set up authenticator app sign-in codes
├── docs/
│   └── Project_Report.docx  # Coursework technical report
├── .streamlit/
│   ├── config.toml           # Shared app colors and layout theme
│   └── secrets.toml.example  # Safe example; never put a real key here
├── DATA/
│   ├── raw.csv               # Downloaded source snapshot
│   └── app.db                # Local SQLite database, created by the app
├── fetch_data.py             # Fetch and clean the API data
├── load_data.py              # Load the CSV into SQLite
├── main.py                   # Registration, login and home page
├── requirements.txt          # Python dependencies
├── test_database.py          # Small database inspection script
└── tests/
    ├── test_ai.py            # AI data-answer checks
    ├── test_db.py            # New database initialization checks
    ├── test_records.py       # Data and CRUD checks
    ├── test_security.py      # Password and OTP checks
    └── test_session.py      # Login session and page protection checks
```

## Data and account security

`CountryDataPipeline` in `fetch_data.py` keeps the API fetch, validation, cleaning and save steps together. Its `fetch`, `clean` and `run` methods make the data path reusable and testable.

Passwords are hashed with bcrypt, which generates a unique salt for each password. New usernames are checked against a regular expression (3–20 characters, starting with a letter and containing letters, numbers or underscores). New passwords must be at least 10 characters and include uppercase and lowercase letters, a number and a symbol. The app stores password hashes rather than passwords and checks logins with `bcrypt.checkpw`. Users can enable time-based one-time passwords from the Account Security page; they will then need the current code from their authenticator app at login. Database values use SQL placeholders. Column names used by record operations are checked against the table schema before they are placed into SQL statements. The real AI API key belongs in an environment variable or ignored `secrets.toml`, never in source code or Git.

For the map, run `python fetch_data.py` and then `python load_data.py` after installing dependencies. This adds latitude and longitude to the saved country records. Existing accounts and records remain available when the app adds the OTP columns to an older user database.

PyOTP creates the authenticator secret and verifies time-based codes. See the [PyOTP documentation](https://pyauth.github.io/pyotp/) for compatible authenticator apps and setup details.

## Checks

Run the automated checks with `python -m pytest tests -q`. The suite covers CSV loading, CRUD operations, search validation, data cleaning, malformed API responses, AI data answers, password registration and checking, authenticator-code reuse prevention, and logged-out page protection. To print the current local user and record counts, run `python test_database.py`.

## Deployment

The app can be deployed to Streamlit Community Cloud by selecting the repository's `main` branch and `main.py` as the entry point. Add a fresh `AI_API_KEY` in the app's Secrets settings if you want to enable AI chat. Never upload `.streamlit/secrets.toml` or `DATA/app.db` to a public repository. The tracked `DATA/raw.csv` seeds the records table the first time the deployed app starts.

## Acknowledgements

- **Data:** disease.sh COVID-19 Countries API.
- **Libraries:** Streamlit, pandas, requests, bcrypt, PyOTP and the OpenAI Python client.
- **Generative AI:** OpenAI ChatGPT/Codex was used to help interpret the Week 12 lab and draft or refine the AI helper, chat page, README and report. The submitted code should be reviewed and understood by the student.

Coursework project for CST1510, Middlesex University.


