"""Fraction of bugs whose fix location is touched by the metric's measured code - the main"""




# ---------------------------------------------- 3d. metamorphic-testing style measures
def fix_location_overlap(covered_by_bug, fix_lines_by_bug) -> float:
    """
    Fraction of bugs whose fix location is touched by the metric's measured code - the main
    validity check of *Metamorphic Coverage* (Ba, Jiang & Rigger; 50 of 64 bugs).
    Both arguments map bug id -> collection of code locations (e.g. ``"file.c:123"``).
    Bugs without a recorded fix location are ignored. ``covered_by_bug`` must hold the MC lines of the bug's
    suite (not plain coverage), as in the paper's Table 2.
    """
    ids = [b for b, lines in fix_lines_by_bug.items() if len(lines) > 0]
    if not ids:
        return 0.0
    hit = sum(1 for b in ids if set(covered_by_bug.get(b, ())) & set(fix_lines_by_bug[b]))
    return float(hit / len(ids))
