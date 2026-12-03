from twenty.settings import setting

DATABASE_URL = setting("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/twenty_questions")
FRONTEND_ORIGIN = setting("FRONTEND_ORIGIN", "http://localhost:3000")
APP_ENV = setting("APP_ENV", "development")
SESSION_DAYS = int(setting("SESSION_DAYS", "7"))
RESET_MINUTES = 30
COOKIE = "tq_session"
