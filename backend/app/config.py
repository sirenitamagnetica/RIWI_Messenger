from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_host: str = "db"
    postgres_port: int = 5432
    postgres_db: str = "bd_andrea_lizcano_nakamoto"

    # El backend siempre se conecta como rw_app_user (rol de aplicación sin
    # BYPASSRLS), nunca como rw_admin.
    app_db_user: str = "rw_app_user"
    app_db_password: str = "changeme"

    jwt_secret_key: str = "dev-secret-change-me"
    jwt_refresh_secret: str = "dev-refresh-secret-change-me"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    openai_api_key: str = ""
    openai_embedding_model: str = "text-embedding-3-small"
    openai_chat_model: str = "gpt-4o"

    system_prompt_version: str = "v7"

    @property
    def database_url(self) -> str:
        # make_conninfo escapa cada componente (crítico: la password puede
        # contener '@' u otros caracteres que romperían una URL armada a mano).
        from psycopg.conninfo import make_conninfo

        return make_conninfo(
            host=self.postgres_host,
            port=self.postgres_port,
            dbname=self.postgres_db,
            user=self.app_db_user,
            password=self.app_db_password,
        )


settings = Settings()
