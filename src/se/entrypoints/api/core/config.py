from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    # SECURITY: Add secret key loading
    SECRET_KEY: str = (
        '92d3140989622cee3922d2b0261627aa8eaa2919be14b59382628910322492f9'
    )


settings = Settings()
