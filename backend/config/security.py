
import os

# JWT configuration shared by authentication modules.
SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing. "
        "Set it in your environment before starting the backend."
    )

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7
GOOGLE_CLIENT_ID = os.getenv("1077386193982-3bfdlotiangt7n7mom83e9o9bhiu02ub.apps.googleusercontent.com")