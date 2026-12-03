import os

import pytest

from helpers.http_client import ApiClient

TARGET_URL = os.getenv("TRANSALCA_TARGET_URL", "").strip().rstrip("/")


@pytest.fixture(autouse=True)
def external_services_stubbed():
    yield []


@pytest.fixture(autouse=True)
def _app_config_for_server_tests(request):
    if TARGET_URL:
        yield
        return
    flask_app = request.getfixturevalue("flask_app")
    flask_app.config.update(SECRET_KEY="integration-tests-secret", TESTING=False)
    yield


@pytest.fixture(scope="session")
def base_url(request):
    if TARGET_URL:
        return TARGET_URL
    return request.getfixturevalue("live_server")


@pytest.fixture
def anon(base_url):
    with ApiClient(base_url) as client:
        client.headers["User-Agent"] = "transalca-pruebas/1.0"
        yield client
