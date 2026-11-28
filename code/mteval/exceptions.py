"""
Custom exceptions for the MTEval framework.
"""

class MTEvalError(Exception):
    """Base exception for all MTEval errors."""
    pass

class ZenodoDownloadError(MTEvalError):
    """Raised when an error occurs while fetching dataset from Zenodo."""
    pass

class IntegrityError(MTEvalError):
    """Raised when SHA-256 verification of a dataset fails."""
    pass

class SubjectNotFoundError(MTEvalError):
    """Raised when a requested benchmark subject cannot be found."""
    pass

class MetricNotFoundError(MTEvalError):
    """Raised when a requested adequacy metric is not registered."""
    pass

class TelemetryCorruptedError(MTEvalError):
    """Raised when binary .npz telemetry files cannot be decoded."""
    pass
