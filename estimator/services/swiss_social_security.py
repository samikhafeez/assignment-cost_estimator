from decimal import Decimal

# Swiss social security rates for 2026

AHV_RATE = Decimal("0.0435")
IV_RATE = Decimal("0.007")
EO_RATE = Decimal("0.0025")

ALV_RATE = Decimal("0.011")
ALV_CEILING = Decimal("148200")

def calculate_swiss_social_security(
    gross_pay_chf: Decimal,
) -> dict:
    if not gross_pay_chf.is_finite() or gross_pay_chf < 0:
        raise ValueError("Gross pay must be a valid non-negative amount.")

    ahv = gross_pay_chf * AHV_RATE
    iv = gross_pay_chf * IV_RATE
    eo = gross_pay_chf * EO_RATE

    ahv_iv_eo = ahv + iv + eo

    alv_base = min(gross_pay_chf,ALV_CEILING)
    alv = alv_base * ALV_RATE

    total_contributions = ahv_iv_eo + alv

    return{
        "ahv_chf": ahv,
        "iv_chf":iv,
        "eo_chf": eo,
        "ahv_iv_eo_chf": ahv_iv_eo,
        "alv_base_chf": alv_base,
        "alv_chf": alv,
        "total_contributions_chf": total_contributions,

    }