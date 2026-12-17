# Personality AI University Project

## Setup (Windows PowerShell)
1. Install Python 3.10+ and extract this ZIP.
2. Open the project folder in VS Code.
3. Terminal:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train_model.py
python app.py
```
4. Open http://127.0.0.1:5000

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

## Admin
URL: http://127.0.0.1:5000/admin/login
Demo username: admin
Demo password: Admin@123

Set ADMIN_USERNAME, ADMIN_PASSWORD and SECRET_KEY environment variables before deployment.

## Dataset format
Bundled file: data/personality_dataset.csv (600 synthetic demo rows).
Required columns: Q1..Q50 (values 1–5), Personality (Introvert/Ambivert/Extrovert), and Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism (values 0–100).

## Features
- 50-question questionnaire
- Personality classification
- Big Five regression scores
- Admin CSV upload and model retraining
- Random Forest / Extra Trees / Logistic Regression comparison
- Accuracy, weighted precision, recall and F1
- Confusion matrix and metric graphs
- Dashboard statistics and average Big Five graph
- Search/filter prediction history
- SQLite persistence

## Important research limitation
The included dataset is synthetic, generated for software demonstration. Metrics on it do not establish real-world validity. For a credible research project, replace it with an appropriately licensed public dataset or ethically collected data with informed consent. This is not a clinical assessment or diagnosis.
