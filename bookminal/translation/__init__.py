"""Optional, fully offline EPUB translation support."""
from .service import TranslationService, TranslationCancelled
from .models import ModelManager, ModelSpec

__all__ = ["TranslationService", "TranslationCancelled", "ModelManager", "ModelSpec"]
