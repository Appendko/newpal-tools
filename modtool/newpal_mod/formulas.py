"""Damage, as the DVD version works it out. The results vary by about 5 % in the game.

Optional: without this file the tool works, only without the prediction.
"""
HERO_BLOW = {1: 1.0, 2: 0.4, 3: 0.4, 4: 0.36, 5: 2.0, 6: 1.0, 7: 0.9, 8: 0.76}
SWORD = {11: 1.0, 13: 0.75, 16: 1.0}
ELEMENTS = {21: 59, 22: 65, 23: 71, 24: 77, 25: 83, 26: 89}
TESTED = {1, 2, 5, 11, 12, 13, 16, 21, 22, 23, 24, 25, 26, 51}


def damage(kind, power, actor, target):
    """actor, target: {number of the value: value}, equipment included (29 武術, 35 靈力, 41 防禦, 53 吉運, 23 MP, 59... resistances).
    Returns the middle value, or None for a kind that is not understood."""
    a, t = (lambda n: actor.get(n, 0)), (lambda n: target.get(n, 0))
    quarter, twelfth = (lambda v: int(v / 4)), (lambda v: int(v / 12))
    if kind in HERO_BLOW:
        return max(1, a(29) / .72 / (t(53) or 1) * (1 - t(41) / 100) * HERO_BLOW[kind])
    if kind in SWORD:
        return max(1, (power * 7.2 + quarter(a(29)) + twelfth(a(35))) * SWORD[kind])
    if kind == 12:
        return max(1, a(23) * 9)
    if kind in ELEMENTS:
        return max(1, (power * 7.2 + quarter(a(35)) + twelfth(a(29))) * t(ELEMENTS[kind]) / 100)
    if kind in (51, 52):
        return max(1, max(0, a(29) / .72 - t(41)) * (2 if kind == 52 else 1))
    return None
