# ui/auth.py
import os
import json
import hashlib
import streamlit as st
import functools
import secrets
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONFIG_JSON = os.path.join(ROOT, "config.json")
CREDENTIALS_JSON = os.path.join(ROOT, "credentials.json")
SESSIONS_JSON = os.path.join(ROOT, "sessions.json")

def _hash_password(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

def _load_users():
    try:
        if os.path.exists(CREDENTIALS_JSON):
            with open(CREDENTIALS_JSON, "r") as f:
                data = json.load(f)
                return data.get("users", {})
        if os.path.exists(CONFIG_JSON):
            with open(CONFIG_JSON, "r") as f:
                cfg = json.load(f)
                return cfg.get("users", {})
    except Exception:
        pass
    return {
        "admin": {"password_hash": _hash_password("admin"), "role": "admin"},
        "tukang": {"password_hash": _hash_password("parkir"), "role": "tukang_parkir"}
    }

def authenticate(username: str, password: str):
    users = _load_users()
    if username in users:
        if users[username].get("password_hash") == _hash_password(password):
            return {"username": username, "role": users[username].get("role", "tukang_parkir")}
    return None

def _load_sessions():
    try:
        if os.path.exists(SESSIONS_JSON):
            with open(SESSIONS_JSON, "r", encoding="utf-8") as f:
                return json.load(f) or {}
    except Exception:
        pass
    return {}

def _save_sessions(sessions: dict) -> bool:
    try:
        tmp = SESSIONS_JSON + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sessions, f, indent=2, ensure_ascii=False)
        os.replace(tmp, SESSIONS_JSON)
        return True
    except Exception:
        return False

def init_session():
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "username" not in st.session_state:
        st.session_state["username"] = None
    if "role" not in st.session_state:
        st.session_state["role"] = None

    if st.session_state.get("logged_in"):
        return

    try:
        token = st.query_params.get("session")
        if token:
            info = _validate_token(token)
            if info:
                st.session_state["logged_in"] = True
                st.session_state["username"] = info.get("username")
                st.session_state["role"] = info.get("role")
    except Exception:
        pass

def _safe_set_session_query(token=None):
    try:
        if token:
            st.query_params["session"] = token
        else:
            if "session" in st.query_params:
                del st.query_params["session"]
    except Exception:
        pass

def _safe_rerun():
    try:
        st.experimental_rerun()
        return
    except Exception:
        pass
    try:
        from streamlit.runtime.scriptrunner import RerunException
        raise RerunException()
    except Exception:
        pass
    try:
        st.stop()
    except Exception:
        return

def login_page():
    init_session()
    st.markdown("## 🔐 Login")
    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username", key="auth_username")
        password = st.text_input("Password", type="password", key="auth_password")
        submitted = st.form_submit_button("Login")
        if submitted:
            auth_info = authenticate(username.strip(), password)
            if auth_info:
                st.session_state["logged_in"] = True
                st.session_state["username"] = auth_info["username"]
                st.session_state["role"] = auth_info["role"]
                token = _create_session_token(auth_info["username"], auth_info["role"])
                _safe_set_session_query(token)
                st.success(f"Logged in as {auth_info['username']} ({auth_info['role']})")
                _safe_rerun()
            else:
                st.error("Invalid credentials")

def logout():
    try:
        token = st.query_params.get("session")
        if token:
            sessions = _load_sessions()
            sessions.pop(token, None)
            _save_sessions(sessions)
    except Exception:
        pass
    for k in ("logged_in", "username", "role"):
        if k in st.session_state:
            st.session_state.pop(k)
    _safe_set_session_query(None)
    _safe_rerun()

def is_logged_in():
    init_session()
    return bool(st.session_state.get("logged_in", False))

def current_user():
    init_session()
    return st.session_state.get("username"), st.session_state.get("role")

def require_role(allowed_roles):
    init_session()
    role = st.session_state.get("role")
    if not st.session_state.get("logged_in", False):
        st.warning("Please login to access this page.")
        return False
    if isinstance(allowed_roles, (list, tuple)):
        allowed = allowed_roles
    else:
        allowed = [allowed_roles]
    if role not in allowed:
        st.error("Access denied: insufficient permissions.")
        return False
    return True

def role_required(allowed_roles):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            init_session()
            if not st.session_state.get("logged_in", False):
                login_page()
                return
            role = st.session_state.get("role")
            allowed = allowed_roles if isinstance(allowed_roles, (list, tuple)) else [allowed_roles]
            if role not in allowed:
                st.error("Access denied: insufficient permissions.")
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator

def _create_session_token(username: str, role: str, ttl_seconds: int = 24 * 3600) -> str:
    try:
        token = secrets.token_urlsafe(24)
        expires = int(time.time()) + int(ttl_seconds)
        sessions = _load_sessions() or {}
        sessions[token] = {"username": username, "role": role, "expires": expires}
        _save_sessions(sessions)
        return token
    except Exception:
        return ""

def _validate_token(token: str):
    if not token:
        return None
    try:
        sessions = _load_sessions() or {}
        info = sessions.get(token)
        if not info:
            return None
        expires = int(info.get("expires", 0))
        now = int(time.time())
        if expires != 0 and now > expires:
            sessions.pop(token, None)
            _save_sessions(sessions)
            return None
        return info
    except Exception:
        return None
