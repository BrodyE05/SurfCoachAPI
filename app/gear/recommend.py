from .rules import BOARD_TEMPLATES, FINS, LEASH_CORD, LEASH_WHY
from .schemas import BoardRec, FinRec, GearOption, LeashRec

CM_PER_INCH = 2.54


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def recommend(height_cm: int, weight_kg: float, skill: str) -> list[GearOption]:
    """Pure function: body measurements and skill in, gear options out.

    No database and no web code in here, so it is easy to test.
    """
    if skill not in BOARD_TEMPLATES:
        raise ValueError(f"Unknown skill: {skill}")

    height_in = height_cm / CM_PER_INCH
    cord = LEASH_CORD[skill]
    options: list[GearOption] = []

    for t in BOARD_TEMPLATES[skill]:
        clamp_lo, clamp_hi = t.length_clamp_in
        length_lo = round(_clamp(height_in + t.offset_in[0], clamp_lo, clamp_hi))
        length_hi = round(_clamp(height_in + t.offset_in[1], clamp_lo, clamp_hi))

        vol_lo = round(weight_kg * t.volume_per_kg[0], 1)
        vol_hi = round(weight_kg * t.volume_per_kg[1], 1)

        leash_ft = int(_clamp(round(length_hi / 12), 6, 10))
        fin = FINS[t.fins_key]

        options.append(
            GearOption(
                id=t.key,
                board=BoardRec(
                    type=t.name,
                    length_in=(length_lo, length_hi),
                    volume_l=(vol_lo, vol_hi),
                    why=t.why,
                ),
                fins=FinRec(key=t.fins_key, setup=fin.name, why=fin.why),
                leash=LeashRec(
                    length_ft=leash_ft,
                    cord=cord,
                    why=LEASH_WHY[cord],
                ),
            )
        )

    return options