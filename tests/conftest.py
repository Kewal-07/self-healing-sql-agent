import pytest

from backend.db.seed_data import seed_database


@pytest.fixture(autouse=True)
def seeded_database():
    seed_database()
