"""Provider-independent image generation contract.

No provider is enabled by default. Manual ChatGPT Images imports can be recorded
through the normal asset ingestion path without API keys or external billing.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GenerationRequest:
    prompt: str
    view: str
    reference_asset_ids: tuple[str, ...] = ()


class ImageProvider:
    name = "unconfigured"

    def generate(self, request: GenerationRequest) -> None:
        raise RuntimeError("No image generation provider is configured; manual import is supported")
