TORTOISE_ORM = {
    "connections": {"default": "sqlite://repository/db/musicapi.db"},
    "apps": {
        "models": {
            "models": ["repository.models"],
            "default_connection": "default",
         }
    },
    "use_tz": False,
    "timezone": "UTC"
}
