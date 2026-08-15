class RecommendationError(Exception):
    """Base domain exception."""


class DataValidationError(RecommendationError):
    """Raised when an input violates the data contract."""


class DependencyUnavailable(RecommendationError):
    """Raised when an optional serving dependency is unavailable."""
