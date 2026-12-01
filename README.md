# EventMaster

EventMaster is a Flask/Jinja web application with Tailwind CSS and Firebase Cloud Firestore.

## Stack
- Backend: Python / Flask
- UI: Jinja templates, HTML, JavaScript and Tailwind CSS
- Database: Cloud Firestore (Firebase Admin SDK)

## Setup (Windows PowerShell)
1. Create a Firebase project, enable Firestore Database (Native mode), and create a service-account key (Project settings > Service accounts > Generate new private key). Keep the JSON private.
2. Save the downloaded JSON file in the project root as `firebase-service-account.json` (or configure the path in `.env`). Do not commit this file.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```
4. Generate a strong secret key and set it in `.env`. Configure `FIREBASE_SERVICE_ACCOUNT` to the service account JSON path.
5. Run locally: `python app.py` and open http://127.0.0.1:5000.

Firestore collections used: `users`, `events`, `registrations`. The server uses Firebase Admin SDK; never expose service account credentials or use them in client-side JavaScript.

## Production notes
Use HTTPS, a strong secret, a non-memory rate-limit backend, backup/export policy, and restrict service-account permissions. This project still requires a deployment-specific review and end-to-end testing before production use.

## Production CSS build (Tailwind)

Tailwind is compiled locally instead of loaded from its CDN at runtime. Requires Node.js/npm.

```powershell
npm install
npm run build:css
python app.py
```

The build generates `static/css/tailwind.min.css`. Rebuild after changing template classes. Do not deploy before generating this file.
