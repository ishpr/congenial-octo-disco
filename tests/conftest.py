"""Point the app at a throwaway SQLite file before anything imports app.config."""
import os
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["DATA_BACKEND"] = "sqlite"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:  # the with-block runs startup (create + seed)
        yield c
