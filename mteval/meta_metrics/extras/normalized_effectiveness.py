"""Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants"""




def normalized_effectiveness(killed, covered) -> float:
    """
    Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants
    the suite *covers* (depth rather than breadth). 0 if nothing is covered. ``covered`` must count only
    non-equivalent mutants (Inozemtseva & Holmes, Sec. 3.6); the caller is responsible for that.
    """
    covered = float(covered)
    return float(killed) / covered if covered > 0 else 0.0
