# Mood-Based Music Recommender (Single-file Flask app)

This repository contains a single-file Flask app (`app.py`) that:
- Accepts an uploaded image (face)
- Uses Google Cloud Vision Face Detection to estimate emotion
- Queries YouTube Data API for music matching the detected mood
- Returns a simple list of YouTube links

## How to run locally

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Create a Google Cloud service account with the Vision API enabled and download the JSON key.
   Set environment variable:
   - Linux / macOS:
     ```
     export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
     export YOUTUBE_API_KEY="YOUR_YOUTUBE_API_KEY"
     ```
   - Windows (PowerShell):
     ```
     $env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account.json"
     $env:YOUTUBE_API_KEY="YOUR_YOUTUBE_API_KEY"
     ```

3. Run:
   ```
   python app.py
   ```
   Open http://127.0.0.1:5000/

## Deploying online

- Replit: create a new Replit, upload files, add env vars in Secrets, and run `python app.py`.
- Render / Railway / Fly: Upload repo, set start command `python app.py`, and set environment variables.
- Google App Engine: create `app.yaml` with Python runtime and deploy (remember to include service account securely).

## Notes & Security
- Do NOT commit your service account JSON or API keys to public repos.
- This app uses server-side Vision API; you can adapt it to client-side ML if you prefer no backend.
