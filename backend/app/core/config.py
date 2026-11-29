import os
import json
from typing import Optional, List, Dict, Any, Union
from pydantic import Field, SecretStr, validator, root_validator
from pydantic_settings import BaseSettings
from functools import lru_cache
import logging
from pathlib import Path
from urllib.parse import urlsplit, quote_plus
import yaml
from datetime import timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ConfigSources:
    
    @staticmethod
    def load_env_file(env_file: str = ".env") -> dict:
        if not os.path.exists(env_file):
            return {}
        
        config = {}
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
        return config
    
    @staticmethod
    def load_yaml_file(yaml_file: str = "config.yaml") -> dict:
        if not os.path.exists(yaml_file):
            return {}
        
        with open(yaml_file, 'r') as f:
            return yaml.safe_load(f) or {}
    
    @staticmethod
    def load_json_file(json_file: str = "config.json") -> dict:
        if not os.path.exists(json_file):
            return {}
        
        with open(json_file, 'r') as f:
            return json.load(f)

class Settings(BaseSettings):
    PROJECT_NAME: str = "Chronos Search Engine"
    PROJECT_DESCRIPTION: str = "AI-powered social media search with 6-month temporal analysis"
    VERSION: str = "3.0.0-masterpiece"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    API_V1_STR: str = "/api/v1"
    API_V2_STR: str = "/api/v2"
    PORT: int = 8000
    HOST: str = "localhost"
    WORKERS: int = 4
    WORKER_TIMEOUT: int = 300
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://chron-search.up.railway.app",
        "https://chron-searches.up.railway.app",
        "https://chron-search-8u9ftomjf-karis-projects1.vercel.app",
        "https://chron-search-pjkxhigpr-karis-projects1.vercel.app",
    ]
    
    SECRET_KEY: SecretStr = Field(
        default="local-development-secret-change-me",
        env="SECRET_KEY",
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_EXPIRE_HOURS: int = 24
    VERIFICATION_TOKEN_EXPIRE_MINUTES: int = 10
    
    DATABASE_URL_ENV: Optional[str] = Field(None, env="DATABASE_URL")
    DATABASE_PUBLIC_URL_ENV: Optional[str] = Field(None, env="DATABASE_PUBLIC_URL")
    POSTGRES_URL_ENV: Optional[str] = Field(None, env="POSTGRES_URL")
    POSTGRES_HOST: Optional[str] = Field(None, env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(16719, env="POSTGRES_PORT")
    POSTGRES_USER: Optional[str] = Field(None, env="POSTGRES_USER")
    POSTGRES_PASSWORD: Optional[SecretStr] = Field(None, env="POSTGRES_PASSWORD")   
    POSTGRES_DB: str = Field("defaultdb", env="POSTGRES_DB")
    POSTGRES_POOL_SIZE: int = 20
    POSTGRES_MAX_OVERFLOW: int = 40
    POSTGRES_POOL_TIMEOUT: int = 30
    POSTGRES_ECHO: bool = False
    POSTGRES_POOL_PRE_PING: bool = True
    POSTGRES_POOL_RECYCLE: int = 3600
    POSTGRES_SSL: bool = Field(False, env="POSTGRES_SSL")
    ENABLE_TIMESCALEDB: bool = False
    GOOGLE_CLIENT_ID: Optional[str] = Field(None, env="GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET: Optional[SecretStr] = Field(None, env="GOOGLE_CLIENT_SECRET")
    GITHUB_CLIENT_ID: Optional[str] = Field(None, env="GITHUB_CLIENT_ID")
    GITHUB_CLIENT_SECRET: Optional[SecretStr] = Field(None, env="GITHUB_CLIENT_SECRET")
    BACKEND_URL: str = Field("https://chron-searches.up.railway.app", env="BACKEND_URL")
    FRONTEND_URL: str = Field("https://chron-search-pjkxhigpr-karis-projects1.vercel.app", env="FRONTEND_URL")

    @property
    def TRUSTED_HOSTS(self) -> List[str]:
        hosts = {"localhost", "127.0.0.1"}
        for url in [*self.ALLOWED_ORIGINS, self.BACKEND_URL]:
            hostname = urlsplit(url).hostname
            if hostname:
                hosts.add(hostname)
        if self.HOST not in {"0.0.0.0", "::"}:
            hosts.add(self.HOST)
        return sorted(hosts)

    OAUTH_STATE_EXPIRE_SECONDS: int = 600 
    OAUTH_ALLOW_ACCOUNT_LINKING: bool = True
    OAUTH_AUTO_CREATE_USERS: bool = True
    OAUTH_REQUIRE_VERIFIED_EMAIL: bool = True
    
    @property
    def _raw_database_url(self) -> Optional[str]:
        candidates = (
            self.DATABASE_URL_ENV,
            self.POSTGRES_URL_ENV,
            self.DATABASE_PUBLIC_URL_ENV,
            os.getenv("DATABASE_URL"),
            os.getenv("POSTGRES_URL"),
            os.getenv("DATABASE_PUBLIC_URL"),
        )
        for candidate in candidates:
            if candidate:
                value = candidate.strip().strip("\"'")
                if value:
                    return value
        return None

    @property
    def DATABASE_URL(self) -> str:
        raw_url = self._raw_database_url
        if raw_url:
            url = raw_url.strip()
            if url.startswith("postgres://"):
                url = "postgresql+asyncpg://" + url[len("postgres://"):]
            elif url.startswith("postgresql://"):
                url = "postgresql+asyncpg://" + url[len("postgresql://"):]
            elif url.startswith("postgresql+psycopg://"):
                url = "postgresql+asyncpg://" + url[len("postgresql+psycopg://"):]
            elif not url.startswith("postgresql+asyncpg://") and "://" in url:
                scheme = url.split("://")[0]
                url = f"{scheme}+asyncpg://" + url.split("://", 1)[1]
            return url

        host = self.POSTGRES_HOST or os.getenv("PGHOST") or "localhost"
        port = self.POSTGRES_PORT or int(os.getenv("PGPORT", 5432))
        db = self.POSTGRES_DB or os.getenv("PGDATABASE", "defaultdb")
        user = quote_plus(self.POSTGRES_USER or os.getenv("PGUSER", "postgres"))
        pwd_val = self.POSTGRES_PASSWORD.get_secret_value() if self.POSTGRES_PASSWORD else (os.getenv("PGPASSWORD") or "")
        pwd = quote_plus(pwd_val)
        ssl_suffix = "?ssl=require" if self.POSTGRES_SSL else ""
        return f"postgresql+asyncpg://{user}:{pwd}@{host}:{port}/{db}{ssl_suffix}"
    
    @property
    def DATABASE_URL_SYNC(self) -> str:
        raw_url = self._raw_database_url
        if raw_url:
            url = raw_url.strip()
            if url.startswith("postgresql+asyncpg://"):
                url = "postgresql://" + url[len("postgresql+asyncpg://"):]
            elif url.startswith("postgres://"):
                url = "postgresql://" + url[len("postgres://"):]
            return url

        host = self.POSTGRES_HOST or os.getenv("PGHOST") or "localhost"
        port = self.POSTGRES_PORT or int(os.getenv("PGPORT", 5432))
        db = self.POSTGRES_DB or os.getenv("PGDATABASE", "defaultdb")
        user = quote_plus(self.POSTGRES_USER or os.getenv("PGUSER", "postgres"))
        pwd_val = self.POSTGRES_PASSWORD.get_secret_value() if self.POSTGRES_PASSWORD else (os.getenv("PGPASSWORD") or "")
        pwd = quote_plus(pwd_val)
        ssl_suffix = "?sslmode=require" if self.POSTGRES_SSL else ""
        return f"postgresql://{user}:{pwd}@{host}:{port}/{db}{ssl_suffix}"
    
    @property
    def DATABASE_DSN(self) -> str:
        return self.DATABASE_URL

    @property
    def TEST_DATABASE_URL(self) -> str:
        return os.getenv("TEST_DATABASE_URL") or self.DATABASE_URL
    
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[SecretStr] = Field(None, env="REDIS_PASSWORD")   
    REDIS_MAX_CONNECTIONS: int = 50
    REDIS_SOCKET_TIMEOUT: int = 10
    REDIS_RETRY_ON_TIMEOUT: bool = True
    REDIS_HEALTH_CHECK_INTERVAL: int = 30
    REDIS_DECODE_RESPONSES: bool = True
    REDIS_SSL: bool = Field(False, env="REDIS_SSL")
    REDIS_URL_ENV: Optional[str] = Field(default=None, env="REDIS_URL")

    @property
    def REDIS_URL(self) -> str:
        if self.REDIS_URL_ENV:
            return self.REDIS_URL_ENV

        scheme = "rediss" if self.REDIS_SSL or (self.REDIS_HOST and "upstash.io" in self.REDIS_HOST) else "redis"

        auth = ""
        if self.REDIS_PASSWORD:
            pwd = self.REDIS_PASSWORD.get_secret_value()
            if self.REDIS_HOST and "upstash.io" in self.REDIS_HOST:
                auth = f"default:{pwd}@"
            else:
                auth = f":{pwd}@"

        return f"{scheme}://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    @property
    def redis_url(self) -> str:
        return self.REDIS_URL

    CELERY_BROKER_URL: str = Field(..., env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(..., env="CELERY_RESULT_BACKEND")
    
    @property
    def CELERY_BROKER(self) -> str:
        return self.CELERY_BROKER_URL or self.REDIS_URL_BROKER
    
    @property
    def CELERY_BACKEND(self) -> str:
        return self.CELERY_RESULT_BACKEND or self.REDIS_URL_BACKEND
    
    CELERY_TASK_ALWAYS_EAGER: bool = False
    CELERY_TASK_EAGER_PROPAGATES: bool = True
    CELERY_TASK_SERIALIZER: str = "json"
    CELERY_RESULT_SERIALIZER: str = "json"
    CELERY_ACCEPT_CONTENT: List[str] = ["json"]
    CELERY_TIMEZONE: str = "UTC"
    CELERY_ENABLE_UTC: bool = True
    CELERY_TASK_TRACK_STARTED: bool = True
    CELERY_TASK_TIME_LIMIT: int = 3600
    CELERY_TASK_SOFT_TIME_LIMIT: int = 3000
    CELERY_WORKER_PREFETCH_MULTIPLIER: int = 1
    CELERY_WORKER_MAX_TASKS_PER_CHILD: int = 100
    CELERY_TASK_ACKS_LATE: bool = True
    CELERY_TASK_REJECT_ON_WORKER_LOST: bool = True
    CELERY_TASK_DEFAULT_QUEUE: str = "default"
    CELERY_TASK_ROUTES: Dict[str, Dict] = {
        "app.workers.search_worker.*": {"queue": "search"},
        "app.workers.sweeper_worker.*": {"queue": "sweeper"},
        "app.workers.feedback_worker.*": {"queue": "feedback"},
    }
    
    INSIGHTFACE_MODEL: str = "buffalo_l"
    INSIGHTFACE_PROVIDERS: List[str] = ["CUDAExecutionProvider", "CPUExecutionProvider"]
    INSIGHTFACE_DET_SIZE: tuple = (640, 640)
    INSIGHTFACE_MAX_FACES: int = 1
    INSIGHTFACE_DET_THRESHOLD: float = 0.5
    
    FACE_MATCH_THRESHOLD: float = 0.68
    FACE_MATCH_STRICT_THRESHOLD: float = 0.75
    VOICE_MATCH_THRESHOLD: float = 0.75
    
    WHISPER_MODEL: str = "base"
    WHISPER_DEVICE: str = "cuda"
    WHISPER_COMPUTE_TYPE: str = "float16"
    WHISPER_LANGUAGE: Optional[str] = None
    WHISPER_TASK: str = "transcribe"
    
    INSTAGRAM_ACCESS_TOKEN: Optional[SecretStr] = None
    INSTAGRAM_BUSINESS_ID: Optional[str] = None
    
    FACEBOOK_ACCESS_TOKEN: Optional[SecretStr] = None
    FACEBOOK_APP_ID: Optional[str] = None
    FACEBOOK_APP_SECRET: Optional[SecretStr] = None
    
    TWITTER_BEARER_TOKEN: Optional[SecretStr] = None
    TWITTER_API_KEY: Optional[SecretStr] = None
    TWITTER_API_SECRET: Optional[SecretStr] = None
    
    TIKTOK_ACCESS_TOKEN: Optional[SecretStr] = None
    TIKTOK_REFRESH_TOKEN: Optional[SecretStr] = None
    
    TELEGRAM_BOT_TOKEN: Optional[SecretStr] = None
    
    REDDIT_CLIENT_ID: Optional[str] = None
    REDDIT_CLIENT_SECRET: Optional[SecretStr] = None
    REDDIT_USER_AGENT: str = "ChronosSearch/3.0"
    
    YOUTUBE_API_KEY: Optional[SecretStr] = None
    
    SOCIAL_API_TIMEOUT: int = 30
    SOCIAL_API_RETRIES: int = 3
    SOCIAL_API_BACKOFF_FACTOR: float = 1.0
    SOCIAL_API_BATCH_SIZE: int = 100
    SOCIAL_API_RATE_LIMIT: int = 100
    
    DATA_RETENTION_DAYS: int = 180
    SWEEPER_CRON: str = "0 0 * * *"
    SWEEPER_BATCH_SIZE: int = 10000
    SWEEPER_ARCHIVE_ENABLED: bool = True
    SWEEPER_DELETE_ENABLED: bool = False
    
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60
    RATE_LIMIT_BURST: int = 20
    RATE_LIMIT_PREMIUM_MULTIPLIER: int = 5
    
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/chronos.log"
    LOG_FORMAT: str = "%(asctime)s | %(levelname)s | %(name)s | %(correlation_id)s | %(message)s"
    LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"
    LOG_MAX_SIZE: int = 100 * 1024 * 1024
    LOG_BACKUP_COUNT: int = 10
    LOG_JSON_FORMAT: bool = False
    LOG_SENSITIVE_DATA: bool = False
    
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    METRICS_PATH: str = "/metrics"
    SENTRY_DSN: Optional[SecretStr] = None
    SENTRY_ENVIRONMENT: str = "production"
    SENTRY_TRACES_SAMPLE_RATE: float = 0.1
    SENTRY_PROFILES_SAMPLE_RATE: float = 0.1
    
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[SecretStr] = None
    SMTP_FROM_EMAIL: str = "noreply@chronos.com"
    SMTP_FROM_NAME: str = "Chronos Search"
    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    SMTP_TIMEOUT: int = 30
    
    UPLOAD_DIR: str = "uploads"
    STATIC_DIR: str = "static"
    TEMP_DIR: str = "tmp"
    ASSETS_DIR: str = "assets"

    STRIPE_SECRET_KEY: SecretStr = Field(..., env="STRIPE_SECRET_KEY")
    STRIPE_PUBLISHABLE_KEY: str = Field(..., env="STRIPE_PUBLISHABLE_KEY")
    STRIPE_WEBHOOK_SECRET: SecretStr = Field(..., env="STRIPE_WEBHOOK_SECRET")
    STRIPE_CONNECT_CLIENT_ID: Optional[str] = Field(None, env="STRIPE_CONNECT_CLIENT_ID")

    STRIPE_PRICE_PRO_MONTHLY: str = Field(..., env="STRIPE_PRICE_PRO_MONTHLY")
    STRIPE_PRICE_PRO_YEARLY: str = Field(..., env="STRIPE_PRICE_PRO_YEARLY")
    STRIPE_PRICE_ULTRA_MONTHLY: str = Field(..., env="STRIPE_PRICE_ULTRA_MONTHLY")
    STRIPE_PRICE_ULTRA_YEARLY: str = Field(..., env="STRIPE_PRICE_ULTRA_YEARLY")
    STRIPE_PRICE_VERIFY_BLUE: str = Field(..., env="STRIPE_PRICE_VERIFY_BLUE")
    STRIPE_PRICE_VERIFY_PURPLE: str = Field(..., env="STRIPE_PRICE_VERIFY_PURPLE")
    STRIPE_PRICE_VERIFY_GOLD: str = Field(..., env="STRIPE_PRICE_VERIFY_GOLD")

    STRIPE_PRICE_BOOST_STARTER: str = Field(..., env="STRIPE_PRICE_BOOST_STARTER")
    STRIPE_PRICE_BOOST_STANDARD: str = Field(..., env="STRIPE_PRICE_BOOST_STANDARD")
    STRIPE_PRICE_BOOST_PREMIUM: str = Field(..., env="STRIPE_PRICE_BOOST_PREMIUM")

    REWARDS_MIN_PAYOUT: float = 10.00 
    REWARDS_PLATFORM_CUT: float = 0.40  
    REWARDS_USER_CUT: float = 0.60      
    REWARDS_MONTHLY_CAP: float = 100.00 

    BACKEND_URL: str = Field("http://localhost:8000", env="BACKEND_URL")
    FRONTEND_URL: str = Field("http://localhost:3000", env="FRONTEND_URL")
    
    SEARCH_RESULTS_LIMIT: int = 1000
    SEARCH_CACHE_TTL: int = 300
    SEARCH_CONCURRENT_REQUESTS: int = 10
    
    @validator("ENVIRONMENT")
    def validate_environment(cls, v):
        allowed = ["development", "staging", "production", "testing"]
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}")
        return v
    
    @validator("LOG_LEVEL")
    def validate_log_level(cls, v):
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}")
        return v.upper()
    
    @validator("WHISPER_DEVICE")
    def validate_whisper_device(cls, v):
        allowed = ["cuda", "cpu", "mps"]
        if v not in allowed:
            raise ValueError(f"WHISPER_DEVICE must be one of {allowed}")
        return v
    
    @root_validator(skip_on_failure=True)
    def validate_social_tokens(cls, values):
        if values.get("ENVIRONMENT") == "production":
            social_tokens = [
                values.get("INSTAGRAM_ACCESS_TOKEN"),
                values.get("FACEBOOK_ACCESS_TOKEN"),
                values.get("TWITTER_BEARER_TOKEN"),
                values.get("TIKTOK_ACCESS_TOKEN"),
            ]
            if not any(social_tokens):
                logger.warning(
                    "⚠️ No social platform tokens configured. "
                    "Search will use mock data. This is NOT recommended for production."
                )
        return values
    
    @root_validator(skip_on_failure=True)
    def create_directories(cls, values):
        dirs = [
            values.get("UPLOAD_DIR", "uploads"),
            values.get("STATIC_DIR", "static"),
            values.get("TEMP_DIR", "tmp"),
            values.get("ASSETS_DIR", "assets"),
            os.path.dirname(values.get("LOG_FILE", "logs/chronos.log")),
        ]
        for d in dirs:
            if d and not os.path.exists(d):
                try:
                    os.makedirs(d, exist_ok=True)
                except Exception as e:
                    logger.warning(f"Could not create directory {d}: {e}")
        return values
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"
        
        @classmethod
        def customise_sources(cls, init_settings, env_settings, file_secret_settings):
            return (
                init_settings,
                env_settings,
                file_secret_settings,
                ConfigSources.load_env_file,
                ConfigSources.load_yaml_file,
                ConfigSources.load_json_file,
            )

class SettingsManager:
    
    _instance: Optional[Settings] = None
    _last_modified: float = 0
    _watch_file: Optional[str] = None
    
    @classmethod
    def get_settings(cls) -> Settings:
        env_file = ".env"
        current_mtime = os.path.getmtime(env_file) if os.path.exists(env_file) else 0
        
        if cls._instance is None or current_mtime > cls._last_modified:
            cls._instance = Settings()
            cls._last_modified = current_mtime
            if cls._instance.DEBUG:
                logger.info("🔄 Settings hot-reloaded")
        
        return cls._instance
    
    @classmethod
    def reload(cls):
        cls._instance = None
        return cls.get_settings()

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return SettingsManager.get_settings()

settings = get_settings()