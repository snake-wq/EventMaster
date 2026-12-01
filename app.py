import os
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, request
from flask_login import current_user
from config import get_config
from extensions import login_manager,csrf,limiter
from models import User
from firebase_store import init_firebase
from routes import register_blueprints
from zoneinfo import ZoneInfo
from utils.security import normalize_dt
def create_app():
    app=Flask(__name__); app.config.from_object(get_config())
    if not app.config.get("SECRET_KEY"): raise RuntimeError("SECRET_KEY must be configured")
    init_firebase()
    login_manager.init_app(app); csrf.init_app(app); limiter.init_app(app)
    register_blueprints(app)
    @login_manager.user_loader
    def load_user(uid): return User.get(uid)
    @app.after_request
    def headers(resp):
        resp.headers.setdefault("X-Content-Type-Options","nosniff")
        resp.headers.setdefault("X-Frame-Options","DENY")
        resp.headers.setdefault("Referrer-Policy","strict-origin-when-cross-origin")
        resp.headers.setdefault("Permissions-Policy","geolocation=(), microphone=(), camera=()")
        if app.config.get("SESSION_COOKIE_SECURE"): resp.headers.setdefault("Strict-Transport-Security","max-age=31536000; includeSubDomains")
        if request.path.startswith("/static/"):
            resp.cache_control.public = True
            resp.cache_control.max_age = 31536000
            resp.cache_control.immutable = True
        return resp
    @app.context_processor
    def inject_user(): return {"current_user":current_user}
    @app.template_filter("localtime")
    def localtime(dt,fmt="%d.%m.%Y %H:%M"): return normalize_dt(dt).astimezone(ZoneInfo("Europe/Moscow")).strftime(fmt) if dt else ""
    return app
if __name__=="__main__": create_app().run(host="127.0.0.1",port=5000)
