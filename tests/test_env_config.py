"""Tests for the env_config helper."""

import pytest

from helpers import env_config


class TestGetBaseUrl:
    """Tests for get_base_url function."""

    def test_get_base_url_defaults_to_rs(self, monkeypatch):
        """Test that get_base_url defaults to rs when DATAGOUV_API_ENV is not set."""
        monkeypatch.delenv("DATAGOUV_API_ENV", raising=False)
        url = env_config.get_base_url("datagouv_api")
        assert url == "https://data.gov.rs/api/"

    def test_get_base_url_case_insensitive(self, monkeypatch):
        """Test that get_base_url is case insensitive for environment."""
        monkeypatch.setenv("DATAGOUV_API_ENV", "PROD")
        url = env_config.get_base_url("datagouv_api")
        assert url == "https://www.data.gouv.fr/api/"

    def test_get_base_url_invalid_defaults_to_rs(self, monkeypatch):
        """Test that invalid environment defaults to rs."""
        monkeypatch.setenv("DATAGOUV_API_ENV", "invalid")
        url = env_config.get_base_url("datagouv_api")
        assert url == "https://data.gov.rs/api/"

    @pytest.mark.parametrize(
        "api_name,env,expected_url",
        [
            ("datagouv_api", "demo", "https://demo.data.gouv.fr/api/"),
            ("datagouv_api", "prod", "https://www.data.gouv.fr/api/"),
            ("site", "demo", "https://demo.data.gouv.fr/"),
            ("site", "prod", "https://www.data.gouv.fr/"),
            ("tabular_api", "demo", "https://tabular-api.preprod.data.gouv.fr/api/"),
            ("tabular_api", "prod", "https://tabular-api.data.gouv.fr/api/"),
            ("metrics_api", "demo", "https://metric-api.data.gouv.fr/api/"),
            ("metrics_api", "prod", "https://metric-api.data.gouv.fr/api/"),
            ("crawler_api", "demo", "https://demo-crawler.data.gouv.fr/api/"),
            ("crawler_api", "prod", "https://crawler.data.gouv.fr/api/"),
            ("datagouv_api", "rs", "https://data.gov.rs/api/"),
            ("site", "rs", "https://data.gov.rs/"),
        ],
    )
    def test_get_base_url_for_api_and_env(
        self, monkeypatch, api_name, env, expected_url
    ):
        """Test get_base_url returns correct URL for each API and environment."""
        monkeypatch.setenv("DATAGOUV_API_ENV", env)
        url = env_config.get_base_url(api_name)
        assert url == expected_url

    def test_get_base_url_invalid_api_name(self, monkeypatch):
        """Test that invalid api_name raises KeyError."""
        monkeypatch.setenv("DATAGOUV_API_ENV", "prod")
        with pytest.raises(KeyError, match="Invalid api_name"):
            env_config.get_base_url("invalid_api")

    @pytest.mark.parametrize("api_name", ["tabular_api", "metrics_api", "crawler_api"])
    def test_get_base_url_rs_has_no_secondary_apis(self, monkeypatch, api_name):
        """Test that rs env only provides the main API and site."""
        monkeypatch.setenv("DATAGOUV_API_ENV", "rs")
        assert not env_config.has_api(api_name)
        with pytest.raises(KeyError, match="Invalid api_name"):
            env_config.get_base_url(api_name)


class TestPlatform:
    """Tests for platform helpers."""

    @pytest.mark.parametrize(
        "env,expected_name",
        [("prod", "data.gouv.fr"), ("demo", "data.gouv.fr"), ("rs", "data.gov.rs")],
    )
    def test_get_platform_name(self, monkeypatch, env, expected_name):
        monkeypatch.setenv("DATAGOUV_API_ENV", env)
        assert env_config.get_platform_name() == expected_name
