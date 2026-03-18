"""Output providers for different animation formats."""

from pathlib import Path
from .base import OutputProvider
from .gif_provider import GifOutputProvider
from .webp_provider import WebPOutputProvider
from .webp_dataurl_provider import WebpDataUrlOutputProvider


# Extension -> Provider class mapping
_PROVIDER_MAP: dict[str, type[OutputProvider]] = {
    ".gif": GifOutputProvider,
    ".webp": WebPOutputProvider,
}


def resolve_output_provider(file_path: str) ->OutputProvider:
    """
    Resolve the appropriate output provider based on file extension.

    Args:
        file_path: Output file path (extension determines format)

    Returns:
        An OutputProvider instance

    Raises:
        ValueError: If file extension is not supported
    """
    ext = Path(file_path).suffix.lower()
    provider_class = _PROVIDER_MAP.get(ext)
    if provider_class is None:
        raise ValueError(f"Unsupported file extension: {ext}")
    return provider_class()


__all__ = [
    "OutputProvider",
    "GifOutputProvider",
    "WebPOutputProvider",
    "WebpDataUrlOutputProvider",
    "resolve_output_provider",
]
