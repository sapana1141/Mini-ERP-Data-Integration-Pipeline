import pytest

from app.core.validators import validate_db_name


@pytest.mark.parametrize("name", ["erp_system", "tenant_01", "abc"])
def test_valid_names(name):
    assert validate_db_name(name) == name


@pytest.mark.parametrize("name", [
    "", "ab", "1abc", "Erp", 'erp"; DROP DATABASE erp_master; --',
    "erp system", "erp-system", "a" * 41, "postgres", "template1", "x/../y",
])
def test_invalid_names(name):
    with pytest.raises(ValueError):
        validate_db_name(name)
