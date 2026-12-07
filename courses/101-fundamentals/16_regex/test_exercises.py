"""Grader for 101.16. Each test is named test_<exercise> or test_<exercise>__<detail>."""

from datetime import date

from pyclass import data


def test_is_valid_sku(ex):
    assert ex.is_valid_sku("HG-KIT-00001") is True
    assert ex.is_valid_sku("HG-OUT-98765") is True


def test_is_valid_sku__invalid(ex):
    assert ex.is_valid_sku("hg-kit-00001") is False, "SKU letters must be uppercase"
    assert ex.is_valid_sku("HG-KIT-123") is False, "SKU must have exactly 5 digits"
    assert ex.is_valid_sku("HG-KIT-123456") is False, "SKU must not have 6 digits"
    assert ex.is_valid_sku("XX-KIT-12345") is False, "SKU must start with HG-"
    assert ex.is_valid_sku("HG-KIT-00001 extra") is False, "use fullmatch so trailing text fails"


def test_is_valid_sku__real_data(ex):
    products = data.load("products")
    assert all(ex.is_valid_sku(s) for s in products["sku"].tolist())


def test_extract_promo_codes(ex):
    text = "Use SPRING24 or BLACKFRI25 at checkout; not spring24 or ABC1234."
    assert ex.extract_promo_codes(text) == ["SPRING24", "BLACKFRI25"]
    assert ex.extract_promo_codes("No promos here.") == []


def test_extract_promo_codes__real_promos(ex):
    promos = data.load("promotions")["promo_code"].tolist()
    text = "Active codes: " + ", ".join(promos[:3]) + "."
    assert ex.extract_promo_codes(text) == promos[:3]


def test_normalise_phone(ex):
    assert ex.normalise_phone("(555) 123-4567") == "555-123-4567"
    assert ex.normalise_phone("555.123.4567") == "555-123-4567"
    assert ex.normalise_phone("5551234567") == "555-123-4567"
    assert ex.normalise_phone("1-555-123-4567") == "555-123-4567"
    assert ex.normalise_phone("+1 (555) 123-4567") == "555-123-4567"


def test_normalise_phone__invalid(ex):
    assert ex.normalise_phone("555-123") is None
    assert ex.normalise_phone("2-555-123-4567") is None
    assert ex.normalise_phone("not a phone") is None


def test_parse_any_date(ex):
    assert ex.parse_any_date("2024-03-15") == date(2024, 3, 15)
    assert ex.parse_any_date("03/15/2024") == date(2024, 3, 15)
    assert ex.parse_any_date("15-Mar-2024") == date(2024, 3, 15)
    assert ex.parse_any_date("  15-MAR-2024  ") == date(2024, 3, 15)


def test_parse_any_date__invalid(ex):
    assert ex.parse_any_date("2024-13-01") is None
    assert ex.parse_any_date("not-a-date") is None
    assert ex.parse_any_date("") is None


def test_mask_emails(ex):
    assert (
        ex.mask_emails("Contact ana@harbor.test for help.") == "Contact a***@harbor.test for help."
    )
    assert ex.mask_emails("a@b.co and bob.smith@example.org") == "a***@b.co and b***@example.org"
    assert ex.mask_emails("No email here") == "No email here"
