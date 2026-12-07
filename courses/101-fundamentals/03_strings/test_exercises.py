"""Grader for 101.03."""


def test_clean_name(ex):
    assert ex.clean_name("  harbor   goods  ") == "Harbor Goods"
    assert ex.clean_name("ADA LOVELACE") == "Ada Lovelace"


def test_clean_name__empty(ex):
    assert ex.clean_name("   ") == ""


def test_email_domain(ex):
    assert ex.email_domain("Alex@HarborGoods.EXAMPLE") == "harborgoods.example"
    assert ex.email_domain("  sam@example.org  ") == "example.org"


def test_make_sku(ex):
    assert ex.make_sku("Kitchen", 42) == "HG-KIT-00042"
    assert ex.make_sku("home", 7) == "HG-HOM-00007"
    assert ex.make_sku("outdoors", 123456) == "HG-OUT-123456"


def test_initials(ex):
    assert ex.initials("Ada Lovelace") == "A.L."
    assert ex.initials("  grace   murray hopper  ") == "G.M.H."


def test_initials__empty(ex):
    assert ex.initials("   ") == ""


def test_receipt_line(ex):
    line = ex.receipt_line("Coffee Mug", 2, 12.50, width=30)
    assert len(line) == 30, f"expected width 30, got {len(line)}"
    assert line.startswith("Coffee Mug x2")
    assert line.endswith("$25.00")


def test_receipt_line__default_width(ex):
    line = ex.receipt_line("Kettle", 1, 45.0)
    assert len(line) == 40
    assert line.endswith("$45.00")
