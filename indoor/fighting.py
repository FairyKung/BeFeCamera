import config


def check(people: list[tuple]) -> list[tuple]:
    """
    รับ [(cx, cy, tid), ...]
    คืน list คู่ index (i, j) ที่ใกล้กันเกิน threshold
    """
    if len(people) < config.FIGHTING_MIN_PEOPLE:
        return []

    pairs = []
    for i in range(len(people)):
        for j in range(i + 1, len(people)):
            cx1, cy1, _ = people[i]
            cx2, cy2, _ = people[j]
            dist = ((cx1 - cx2) ** 2 + (cy1 - cy2) ** 2) ** 0.5
            if dist < config.FIGHTING_DISTANCE:
                pairs.append((i, j))
    return pairs
