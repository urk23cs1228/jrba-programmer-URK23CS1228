
import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


def test_chargeable_weight_uses_higher_volumetric():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5


def test_chargeable_weight_uses_higher_actual():
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_with_rupees_and_comma():
    assert billing.parse_amount("Rs 1,250") == 1250


def test_parse_amount_with_spaces():
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_boundaries():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_creates_new_list():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)

    assert len(first) == 1
    assert len(second) == 1
    assert second[0] == {
        "description": "Parcel VPS1002",
        "amount": 90
    }


# ---- my own tests below ----
