from itsdangerous import URLSafeTimedSerializer
from starlette.requests import Request
from starlette.responses import RedirectResponse
from app.config import SECRET_KEY, ADMIN_USERNAME, ADMIN_PASSWORD

_serializer = URLSafeTimedSerializer(SECRET_KEY)
SESSION_COOKIE = "tf_session"


def create_session_token(username: str) -> str:
    return _serializer.dumps({"user": username})


def verify_session(token: str) -> str | None:
    try:
        data = _serializer.loads(token, max_age=86400)
        return data.get("user")
    except Exception:
        return None


def get_current_user(request: Request) -> str | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    return verify_session(token)


def require_auth(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=302)
    return None


def check_credentials(username: str, password: str) -> bool:
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD
