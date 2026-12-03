class AIProviderError(Exception):
    """Base exception for AI provider failures."""


class AIProviderTimeoutError(AIProviderError):
    pass


class AIProviderUnavailableError(AIProviderError):
    pass


class AIRateLimitError(AIProviderError):
    pass


class AIProviderRequestError(AIProviderError):
    pass
