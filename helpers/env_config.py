import os

_ENV_TARGETS = {
    "demo": {
        "datagouv_api": "https://demo.data.gouv.fr/api/",
        "site": "https://demo.data.gouv.fr/",
        "tabular_api": "https://tabular-api.preprod.data.gouv.fr/api/",
        "metrics_api": "https://metric-api.data.gouv.fr/api/",  # No demo/preprod for Metrics API
        "crawler_api": "https://demo-crawler.data.gouv.fr/api/",
    },
    "prod": {
        "datagouv_api": "https://www.data.gouv.fr/api/",
        "site": "https://www.data.gouv.fr/",
        "tabular_api": "https://tabular-api.data.gouv.fr/api/",
        "metrics_api": "https://metric-api.data.gouv.fr/api/",
        "crawler_api": "https://crawler.data.gouv.fr/api/",
    },
    # Serbian national Open Data portal (also runs udata). It only exposes the
    # main API: there is no Tabular, Metrics or Crawler API.
    "rs": {
        "datagouv_api": "https://data.gov.rs/api/",
        "site": "https://data.gov.rs/",
    },
}

DEFAULT_ENV = "rs"

_PLATFORM_NAMES = {
    "demo": "data.gouv.fr",
    "prod": "data.gouv.fr",
    "rs": "data.gov.rs",
}


def get_env_name() -> str:
    """
    Return the current environment name from DATAGOUV_API_ENV.

    Defaults to rs (data.gov.rs) if not set or invalid.
    """
    env_name: str = os.getenv("DATAGOUV_API_ENV", DEFAULT_ENV).strip().lower()
    if env_name not in _ENV_TARGETS:
        env_name = DEFAULT_ENV
    return env_name


def has_api(api_name: str) -> bool:
    """Return True if the current environment provides the given API."""
    return api_name in _ENV_TARGETS[get_env_name()]


def get_platform_name() -> str:
    """Return the public name of the Open Data platform for the current environment."""
    return _PLATFORM_NAMES[get_env_name()]


def get_base_url(api_name: str) -> str:
    """
    Get the base URL for a specific API in the current environment.

    Reads DATAGOUV_API_ENV environment variable (demo|prod|rs). Defaults to rs if not set or invalid.

    Args:
        api_name: API name to get the endpoint for.
                  Valid values: "datagouv_api", "site", "tabular_api", "metrics_api", "crawler_api"

    Returns:
        The API endpoint URL as a string.

    Raises:
        KeyError: If api_name is not a valid API name.
    """
    env_name: str = get_env_name()
    config: dict = _ENV_TARGETS[env_name]
    if api_name not in config:
        raise KeyError(
            f"Invalid api_name for env {env_name!r}: {api_name}. "
            f"Valid values are: {', '.join(config.keys())}"
        )
    return config[api_name]
