SECRET_KEY = "tests-only-not-secret"

INSTALLED_APPS = ["impactco2"]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
    }
]

USE_I18N = True
USE_TZ = True
LANGUAGE_CODE = "en"
