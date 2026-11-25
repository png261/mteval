"""MS_mt where crashes and timeouts also count as kills (as Mull reports them)."""

from mteval.metrics.base import register_metric
from mteval.references import LIU_MS_CRASH
from mteval.metrics.fault.ms_mt import MTMutationScore


@register_metric("MS_mt_crash", category="mutation", source=LIU_MS_CRASH)
class MTMutationScoreWithCrashes(MTMutationScore):
    """MS_mt where crashes and timeouts also count as kills (as Mull reports them)."""

    include_crashes = True
