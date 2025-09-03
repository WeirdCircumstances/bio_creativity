from .base import *
import environ

# SECURITY WARNING: don't run with debug turned on in production!
env = environ.Env(
    # set casting, default value
    DEBUG=(bool, False),
)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-422nhvm1ke2b703c^#nuif)mzq($b5i!a6gl%$0qm$sbonaxt!"

# SECURITY WARNING: define the correct hosts in production!
DEBUG = env('DEBUG')
ALLOWED_HOSTS = env("DJANGO_ALLOWED_HOSTS").split(" ")

print('+++++++++++++++++ DEBUG = ' + str(DEBUG) + ' +++++++++++++++++++++++')

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DATABASES = {
    "default": {
        "ENGINE": env("SQL_ENGINE"),
        "NAME": env('DB_NAME'),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("DB_HOST"),
        "PORT": env("DB_PORT"),
    }
}

# import all system variables to Django, if not already defined
for key, value in env.ENVIRON.items():
    if key.isupper() and key not in globals():
        globals()[key] = value

try:
    from .local import *
except ImportError:
    pass
