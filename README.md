# JobGuard – Fake Job Advertisement Detection

Website plus a Python back end for the project *AI-Based Fake Job Advertisement Detection and Employment Fraud Prevention System*.

- **Front end** (`index.html`, `style.css`, `app.js`, `config.js`): paste an ad, get a risk score, reasons, highlighted phrases and safety advice.
- **Back end** (`backend/`): Flask API that runs a **TF-IDF + Logistic Regression** classifier (scikit-learn) together with rule checks, and stores minimal reports in SQLite.

Final risk score = rule score (0–100) + up to 40 points from the model's fraud probability, capped at 100. Rules and model are both shown to the user as reasons, never as proof.

## 1. Run it on your computer
```bash
cd backend
pip install -r requirements.txt
python train.py --data fake_job_postings.csv     # real training, see below
python app.py
```
Open http://127.0.0.1:5000. The Flask server serves the website and the API together.

## 2. Get a real dataset and train
Download the public EMSCAD "Fake Job Postings" CSV (Vidros et al., 2017; available on Kaggle) and put it in `backend/`. It needs a `fraudulent` column (0/1) and text columns such as `title`, `company_profile`, `description`, `requirements`, `benefits`.
`train.py` holds out 20% of the data, then prints **precision, recall, F1 and a confusion matrix** and saves `model.joblib` and `metrics.json`. Report those measured numbers in your paper; do not quote numbers you have not measured.

`python train.py --demo` trains on 20 made-up sentences just to check the pipeline runs. It is **not** a usable model.

## 3. Publish
- **Front end on GitHub Pages:** upload `index.html`, `style.css`, `app.js`, `config.js` to a repository, then Settings → Pages → Deploy from branch `main` / root.
- **Back end:** GitHub Pages cannot run Python. Host `backend/` on a service such as Render or PythonAnywhere (start command `gunicorn app:app`, with `model.joblib` present, so train there or commit the file), set env var `ALLOWED_ORIGIN=https://<you>.github.io`, then put the API URL in `config.js`:
  `window.JOBGUARD_API = "https://your-api.example.com";`
- If the API is unreachable, the site automatically falls back to browser-only rule checks and says so.

## API
- `POST /api/analyze` `{text, company, site, email}` → `{score, level, reasons, ranges, notes, ml}`
- `POST /api/report` `{level, snippet}` → stores minimal data
- `GET /api/health` → whether a model is loaded, plus its saved test metrics

## Limits
Results depend on dataset quality, scammers change wording, and company/domain data is not verified. Treat output as decision support, not a legal verdict.
