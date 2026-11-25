"""Where a metric or meta-metric comes from.

Every registered metric and meta-metric carries a :class:`Source` saying which paper (and
which definition in it) it implements, how faithfully, and how that was checked.  The
registry reference (``docs/REGISTRY.md``) and ``mteval metrics`` print it, and a test refuses
registrations that do not declare one.

Fidelity
    faithful   same definition as the cited source (checked against ``verified``)
    adapted    based on the source but changed on purpose; ``note`` says how
    standard   textbook statistic / well-known estimator, cited for reference
    novel      introduced by this project; there is no external source to compare with

Verified (what the implementation was compared against)
    original-code  the authors' released code or artifact
    paper          the published definition only (no code available)
    library        a reference implementation of a standard statistic (scipy, dcor, ...)
    none           not verified against an external source (always the case for ``novel``)
"""

from dataclasses import dataclass

FIDELITIES = ("faithful", "adapted", "standard", "novel")
VERIFIED = ("original-code", "paper", "library", "none")


@dataclass(frozen=True)
class Source:
    cite: str                 # "Ba, Jiang & Rigger, Metamorphic Coverage, arXiv:2508.16307 (2025)"; "" if novel
    fidelity: str = "faithful"
    ref: str = ""             # definition / equation / table in the source
    verified: str = "none"
    code: str = ""            # URL of the authors' code / artifact, if any
    note: str = ""            # how we differ, or what could not be checked

    def __post_init__(self):
        if self.fidelity not in FIDELITIES:
            raise ValueError(f"fidelity must be one of {FIDELITIES}, got {self.fidelity!r}")
        if self.verified not in VERIFIED:
            raise ValueError(f"verified must be one of {VERIFIED}, got {self.verified!r}")
        if self.fidelity == "novel":
            if self.cite or self.verified != "none":
                raise ValueError("a novel item has no external source: leave cite empty and verified='none'")
        elif not self.cite:
            raise ValueError("cite is required unless fidelity='novel'")
        if self.fidelity == "adapted" and not self.note:
            raise ValueError("an adapted item must say in 'note' how it differs from the source")

    def short(self) -> str:
        if self.fidelity == "novel":
            return "novel (this project)"
        tail = f", {self.ref}" if self.ref else ""
        return f"{self.cite}{tail}"


def novel(note: str = "") -> Source:
    """Shorthand for an item introduced by this project."""
    return Source(cite="", fidelity="novel", note=note)
