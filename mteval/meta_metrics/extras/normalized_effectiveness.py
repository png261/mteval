"""Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants"""




def normalized_effectiveness(killed, covered) -> float:
    """
    Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants
    the suite *covers* (depth rather than breadth). 0 if nothing is covered.
    """
    covered = float(covered)
    return float(killed) / covered if covered > 0 else 0.0
