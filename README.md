# PhishGuard — Phishing URL Detector

A responsive Flask web app that analyzes URLs for common phishing warning signs.

## Run locally (Windows)

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Deploy to Render

1. Create a GitHub repository and upload the contents of this folder.
2. Sign in to Render and choose **New + → Web Service**.
3. Connect the GitHub repository.
4. Render should detect `render.yaml`. If asked, use:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
5. Click **Create Web Service** and wait for deployment.
6. Open the `onrender.com` URL Render provides. This is the live viva link.

## Important project limitation

This version is a working educational prototype based on transparent URL-pattern heuristics. It is **not a trained machine-learning model**, does not visit or verify the destination website, and cannot guarantee a URL is safe. Do not present its score as a probability or as a verified threat-intelligence result. A later version can add a real labeled dataset, trained classifier, and trusted threat-intelligence API.
