import pytest


# Partagée par tous les fichiers de tests/
@pytest.fixture
def hauteurs():
    return [42.5, 38.0, 81.2]
