import pytest
from llm.rules import compute_claim, age_rate, material_rate


def test_matches_tata_cis_sample():
    # Tata AIG CIS sample: gross 10,000 - depreciation 2,000 = 8,000; - deductible 2,000 = 6,000
    items = [
        {"description": "front bumper", "kind": "part", "material": "plastic", "amount": 4000},
        {"description": "labour", "kind": "labour", "amount": 6000},
    ]
    c = compute_claim(items, age_months=20, deductible=2000)
    assert c["gross_assessed"] == 10000
    assert c["depreciation_total"] == 2000
    assert c["net_assessed"] == 8000
    assert c["payable"] == 6000


@pytest.mark.parametrize("months,rate", [
    (0, 0.0), (6, 0.0), (6.1, 0.05), (12, 0.05), (12.1, 0.10), (24, 0.10),
    (36, 0.15), (48, 0.25), (60, 0.35), (60.1, 0.40), (120, 0.40), (120.1, 0.50),
])
def test_age_bands(months, rate):
    assert age_rate(months) == rate


def test_material_rates():
    assert material_rate("glass", 100) == 0.0
    assert material_rate("fibre", 100) == 0.30
    assert material_rate("plastic", 1) == 0.50
    assert material_rate("metal", 30) == 0.15      # age-based
    with pytest.raises(ValueError):
        material_rate("unobtainium", 5)


def test_paint_consolidated_bill():
    c = compute_claim([{"kind": "paint", "amount": 2000}], 10, 0)
    assert c["depreciation_total"] == 250          # 50% of (25% of 2000)


def test_paint_with_separate_material_cost():
    c = compute_claim([{"kind": "paint", "amount": 2000, "consolidated": False, "material_cost": 600}], 10, 0)
    assert c["depreciation_total"] == 300


def test_tyre_only_is_not_payable():
    c = compute_claim([{"kind": "part", "material": "tyre", "amount": 8000}], 10, 0)
    assert c["gross_assessed"] == 0 and c["payable"] == 0
    assert c["lines"][0]["admissible"] is False


def test_tyre_with_other_damage_is_depreciated_50():
    items = [{"kind": "part", "material": "tyre", "amount": 8000},
             {"kind": "part", "material": "metal", "amount": 5000}]
    c = compute_claim(items, 30, 0)                 # metal at 30 months -> 15%
    assert c["depreciation_total"] == 4000 + 750


def test_depreciation_addon_waives_except_tyre_and_battery():
    items = [{"kind": "part", "material": "plastic", "amount": 1000},
             {"kind": "part", "material": "tyre", "amount": 1000}]
    c = compute_claim(items, 10, 0, addons=["Depreciation Shield"])
    assert c["depreciation_total"] == 500           # only the tyre is depreciated
    assert c["depreciation_addon_applied"] is True


def test_deductible_larger_than_claim_gives_zero():
    c = compute_claim([{"kind": "labour", "amount": 500}], 10, 1000)
    assert c["payable"] == 0
    assert any("deductible" in n.lower() for n in c["notes"])


def test_constructive_total_loss_note():
    c = compute_claim([{"kind": "part", "material": "metal", "amount": 800000}], 10, 0, idv=1000000)
    assert any("75%" in n for n in c["notes"])