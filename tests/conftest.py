"""Shared pytest configuration."""

import os

# The app defaults to the rs (data.gov.rs) environment, but most tests target
# data.gouv.fr services (Tabular, Metrics, Crawler APIs) and its fixtures.
# Keep prod as the test default; set DATAGOUV_API_ENV explicitly to override.
os.environ.setdefault("DATAGOUV_API_ENV", "prod")
