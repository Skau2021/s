from __future__ import annotations

import json
import os
import secrets
from io import BytesIO
from pathlib import Path
from typing import Optional
from zipfile import ZipFile

from authlib.integrations.flask_client import OAuth
from flask import Flask, Response, redirect, render_template_string, request, send_file, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


DEFAULT_USERS_RAW = {
    os.getenv("TRADE_USER", "admin"): os.getenv("TRADE_PASSWORD", "admin123")
}
USER_STORE_PATH = os.getenv("TRADE_USER_STORE", "trade_users.json")

LOGIN_TEMPLATE = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Login - Trade Model</title>
  <style>
    body { font-family: Arial, sans-serif; background: #121212; color: #eee; }
    .container { max-width: 420px; margin: 80px auto; padding: 24px; background: #1f1f1f; border-radius: 14px; box-shadow: 0 12px 32px rgba(0,0,0,0.4); }
    h1 { text-align: center; margin-bottom: 24px; }
    label { display:block; margin-top: 14px; color: #bbb; }
    input { width:100%; padding: 10px 12px; margin-top: 6px; border-radius: 8px; border: 1px solid #333; background: #232323; color: #fff; }
    button { width:100%; padding: 12px; margin-top: 18px; border:none; border-radius:10px; background:#0c7bff; color:#fff; font-weight:700; cursor:pointer; }
    .google { background: #de5246; margin-top: 10px; }
    .bottom { margin-top: 16px; text-align:center; }
    .link { color: #60a5fa; text-decoration:none; }
    .error { color:#ff6b6b; margin-top: 10px; text-align:center; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Login Trade Model</h1>
    {% if error %}
      <div class="error">{{ error }}</div>
    {% endif %}
    <form method="post" action="{{ url_for('login') }}">
      <label for="username">Usuário</label>
      <input id="username" name="username" placeholder="Seu usuário" required>
      <label for="password">Senha</label>
      <input id="password" name="password" type="password" placeholder="Sua senha" required>
      <button type="submit">Entrar</button>
    </form>
    {% if google_enabled %}
      <form method="get" action="{{ url_for('google_login') }}">
        <button type="submit" class="google">Entrar com Google</button>
      </form>
    {% endif %}
    {% if register_enabled %}
      <div class="bottom">
        <a class="link" href="{{ url_for('register') }}">Cadastrar novo usuário</a>
      </div>
    {% endif %}
  </div>
</body>
</html>
"""

REGISTER_TEMPLATE = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Cadastro - Trade Model</title>
  <style>
    body { font-family: Arial, sans-serif; background: #121212; color: #eee; }
    .container { max-width: 420px; margin: 80px auto; padding: 24px; background: #1f1f1f; border-radius: 14px; box-shadow: 0 12px 32px rgba(0,0,0,0.4); }
    h1 { text-align: center; margin-bottom: 24px; }
    label { display:block; margin-top: 14px; color: #bbb; }
    input { width:100%; padding: 10px 12px; margin-top: 6px; border-radius: 8px; border: 1px solid #333; background: #232323; color: #fff; }
    button { width:100%; padding: 12px; margin-top: 18px; border:none; border-radius:10px; background:#10b981; color:#fff; font-weight:700; cursor:pointer; }
    .bottom { margin-top: 16px; text-align:center; }
    .link { color: #60a5fa; text-decoration:none; }
    .error { color:#ff6b6b; margin-top: 10px; text-align:center; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Cadastrar Usuário</h1>
    {% if error %}
      <div class="error">{{ error }}</div>
    {% endif %}
    <form method="post" action="{{ url_for('register') }}">
      <label for="username">Usuário</label>
      <input id="username" name="username" placeholder="Seu usuário" required>
      <label for="password">Senha</label>
      <input id="password" name="password" type="password" placeholder="Sua senha" required>
      <label for="confirm_password">Confirmar Senha</label>
      <input id="confirm_password" name="confirm_password" type="password" placeholder="Repita a senha" required>
      <button type="submit">Cadastrar</button>
    </form>
    <div class="bottom">
      <a class="link" href="{{ url_for('login') }}">Voltar ao login</a>
    </div>
  </div>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Dashboard - Trade Model</title>
  <style>
    body { font-family: Arial, sans-serif; background: #0d1117; color:#e5e7eb; }
    .container { max-width: 760px; margin: 60px auto; padding: 28px; background: #161b22; border-radius: 16px; box-shadow: 0 20px 40px rgba(0,0,0,0.3); }
    h1 { margin-bottom: 20px; }
    .card { background: #0f1724; padding: 18px; border-radius: 14px; margin-bottom: 16px; }
    a { color:#38bdf8; text-decoration:none; }
    .actions { display:flex; flex-wrap:wrap; gap:12px; margin-top: 18px; }
    .button { display:inline-block; padding:12px 18px; border-radius: 12px; background:#2563eb; color:#fff; text-decoration:none; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Bem-vindo, {{ user }}</h1>
    <div class="card">
      <p>Você está autenticado no Trade Model.</p>
      <p>Utilize o painel abaixo para executar funções do modelo ou iniciar a análise gráfica.</p>
    </div>
    <div class="actions">
      <a class="button" href="{{ url_for('run_model') }}">Executar Modelo</a>
      <a class="button" href="{{ url_for('logout') }}">Sair</a>
    </div>
  </div>
</body>
</html>
"""

LANDING_TEMPLATE = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Tradeia - Plataforma de Análise de Trades</title>
  <style>
    body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #0f172a 0%, #020617 100%); color: #f8fafc; margin:0; }
    .hero { min-height:100vh; display:flex; align-items:center; justify-content:center; padding: 40px; }
    .card { max-width: 880px; width:100%; background: rgba(15,23,42,0.95); border: 1px solid rgba(255,255,255,0.08); border-radius: 24px; padding: 40px; box-shadow: 0 30px 80px rgba(0,0,0,0.35); }
    .brand { font-size: 2.8rem; font-weight: 900; letter-spacing: -0.06em; margin-bottom: 8px; }
    .subtitle { color:#94a3b8; margin-bottom:24px; }
    .buttons { display:flex; flex-wrap:wrap; gap:14px; margin-top: 24px; }
    .button { display:inline-flex; align-items:center; justify-content:center; padding: 14px 24px; border-radius: 14px; text-decoration:none; color:#fff; font-weight:700; transition:transform .16s ease, background .16s ease; }
    .button:hover { transform: translateY(-2px); }
    .primary { background:#2563eb; }
    .secondary { background:#0f172a; border:1px solid rgba(255,255,255,0.12); }
    .feature-list { display:grid; grid-template-columns: repeat(auto-fit,minmax(220px,1fr)); gap:16px; margin-top: 32px; }
    .feature { padding:18px; background:#020617; border:1px solid rgba(148,163,184,0.08); border-radius:18px; }
    .feature h3 { margin:0 0 10px; font-size:1rem; color:#e2e8f0; }
    .feature p { margin:0; color:#94a3b8; line-height:1.7; }
  </style>
</head>
<body>
  <div class="hero">
    <div class="card">
      <div class="brand">Tradeia</div>
      <div class="subtitle">O hub de análise de trades com login seguro, download fácil e integração IQ Option.</div>
      <div class="buttons">
        <a class="button primary" href="{{ url_for('download') }}">Baixar Tradeia</a>
        <a class="button secondary" href="{{ url_for('login') }}">Entrar / Registrar</a>
      </div>
      <div class="feature-list">
        <div class="feature">
          <h3>Login seguro</h3>
          <p>Entrar com usuário e senha ou autenticar via Google de forma simples.</p>
        </div>
        <div class="feature">
          <h3>Download fácil</h3>
          <p>Baixe o pacote Tradeia diretamente pelo site em um arquivo ZIP.</p>
        </div>
        <div class="feature">
          <h3>Integração IQ Option</h3>
          <p>Conecte o modelo ao site IQ Option para enviar ordens automaticamente.</p>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""

RESULT_TEMPLATE = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Resultado - Trade Model</title>
  <style>
    body { font-family: Arial, sans-serif; background: #090b11; color: #e2e8f0; }
    .container { max-width: 760px; margin: 60px auto; padding: 28px; background: #111827; border-radius: 16px; box-shadow: 0 20px 40px rgba(0,0,0,0.35); }
    h1 { margin-bottom: 18px; }
    pre { background: #0f172a; padding: 18px; border-radius: 12px; overflow-x:auto; }
    a { color: #60a5fa; text-decoration:none; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Resultado do Modelo</h1>
    <pre>{{ result }}</pre>
    <a href="{{ url_for('dashboard') }}">Voltar ao painel</a>
  </div>
</body>
</html>
"""


def load_users(path: Optional[str] = None) -> dict[str, str]:
    path = Path(path or USER_STORE_PATH)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        users = {user: generate_password_hash(password) for user, password in DEFAULT_USERS_RAW.items()}
        path.write_text(json.dumps(users, indent=2, ensure_ascii=False), encoding="utf-8")
        return users

    try:
        users = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        users = {}

    if not users:
        users = {user: generate_password_hash(password) for user, password in DEFAULT_USERS_RAW.items()}
        path.write_text(json.dumps(users, indent=2, ensure_ascii=False), encoding="utf-8")

    return users


def build_download_zip() -> BytesIO:
    root = Path(__file__).resolve().parents[2]
    files_to_include = [
        root / "README.md",
        root / "requirements.txt",
        root / "pyproject.toml",
        root / "trade_model.py",
    ]
    src_dir = root / "src" / "trade_model"
    for path in src_dir.rglob("*.py"):
        files_to_include.append(path)

    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for path in files_to_include:
            if path.exists():
                archive.write(path, arcname=path.relative_to(root))
    buffer.seek(0)
    return buffer


def save_users(users: dict[str, str], path: Optional[str] = None) -> None:
    path = Path(path or USER_STORE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(users, indent=2, ensure_ascii=False), encoding="utf-8")


def create_app(
    secret_key: Optional[str] = None,
    google_client_id: Optional[str] = None,
    google_client_secret: Optional[str] = None,
    user_store_path: Optional[str] = None,
    allow_registration: bool = True,
) -> Flask:
    app = Flask(__name__)
    app.secret_key = secret_key or os.getenv("TRADE_SECRET_KEY") or secrets.token_urlsafe(32)

    oauth = OAuth(app)
    google_enabled = bool(google_client_id and google_client_secret)
    user_store = user_store_path or os.getenv("TRADE_USER_STORE") or USER_STORE_PATH
    registration_enabled = allow_registration and os.getenv("ALLOW_REGISTRATION", "1").lower() in {"1", "true", "yes"}

    if google_enabled:
        oauth.register(
            name="google",
            client_id=google_client_id,
            client_secret=google_client_secret,
            access_token_url="https://oauth2.googleapis.com/token",
            access_token_params=None,
            authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
            authorize_params=None,
            api_base_url="https://www.googleapis.com/oauth2/v3/",
            client_kwargs={"scope": "openid email profile"},
        )

    @app.route("/")
    @app.route("/tradeia")
    def index() -> str:
        if session.get("user"):
            return redirect(url_for("dashboard"))
        return render_template_string(LANDING_TEMPLATE)

    @app.route("/download")
    def download() -> Response:
        buffer = build_download_zip()
        return send_file(
            buffer,
            mimetype="application/zip",
            as_attachment=True,
            download_name="tradeia.zip",
        )

    @app.route("/login", methods=["GET", "POST"])
    def login() -> str:
        error = None
        users = load_users(user_store)
        if request.method == "POST":
            user = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            if user in users and check_password_hash(users[user], password):
                session["user"] = user
                return redirect(url_for("dashboard"))
            error = "Usuário ou senha incorretos."

        return render_template_string(
            LOGIN_TEMPLATE,
            error=error,
            google_enabled=google_enabled,
            register_enabled=registration_enabled,
        )

    @app.route("/register", methods=["GET", "POST"])
    def register() -> str:
        if not registration_enabled:
            return redirect(url_for("login"))

        error = None
        users = load_users(user_store)
        if request.method == "POST":
            user = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            if not user or not password:
                error = "Informe usuário e senha."
            elif password != confirm:
                error = "As senhas não coincidem."
            elif user in users:
                error = "Usuário já existe."
            else:
                users[user] = generate_password_hash(password)
                save_users(users, user_store)
                return redirect(url_for("login"))

        return render_template_string(REGISTER_TEMPLATE, error=error)

    @app.route("/google-login")
    def google_login() -> str:
        if not google_enabled:
            return redirect(url_for("login"))
        redirect_uri = url_for("google_authorize", _external=True)
        return oauth.google.authorize_redirect(redirect_uri)

    @app.route("/authorize/google")
    def google_authorize() -> str:
        token = oauth.google.authorize_access_token()
        user_info = oauth.google.parse_id_token(token)
        session["user"] = user_info.get("email")
        return redirect(url_for("dashboard"))

    @app.route("/dashboard")
    def dashboard() -> str:
        if not session.get("user"):
            return redirect(url_for("login"))
        return render_template_string(
            DASHBOARD_TEMPLATE,
            user=session.get("user"),
        )

    @app.route("/run-model")
    def run_model() -> str:
        if not session.get("user"):
            return redirect(url_for("login"))

        from trade_model.data import load_data
        from trade_model.features import add_technical_indicators, build_features, create_target
        from trade_model.model import predict_next_candle, train_and_evaluate

        df = load_data(None)
        df = add_technical_indicators(df)
        df = create_target(df)
        X, y = build_features(df)
        model, X_test, y_test = train_and_evaluate(X, y)
        prediction = predict_next_candle(model, X)
        result = (
            f"Direção prevista: {prediction}\n"
            f"A última vela: {X['Close'].iloc[-1]:.6f}\n"
            f"Modelo treinado com {len(X)} amostras."
        )
        return render_template_string(RESULT_TEMPLATE, result=result)

    @app.route("/logout")
    def logout() -> str:
        session.clear()
        return redirect(url_for("login"))

    return app
