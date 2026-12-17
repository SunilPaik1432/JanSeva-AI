"""RC2 localization contract: backend accepts every locale offered by the frontend."""
from pathlib import Path
import re

from app.schemas.all import (
    ChatMessageRequest,
    ChatSessionCreate,
    SUPPORTED_LANGUAGE_PATTERN,
    UserPreferenceUpdate,
)


def _frontend_locales():
    i18n = Path(__file__).resolve().parents[2] / "frontend" / "src" / "lib" / "i18n.ts"
    text = i18n.read_text(encoding="utf-8")
    block = text.split("export const LANGUAGE_LABELS", 1)[1].split("};", 1)[0]
    return re.findall(r"^\s*([a-z]{2,3}):", block, flags=re.M)


def test_frontend_and_backend_locale_sets_match():
    locales = _frontend_locales()
    assert len(locales) == 23
    for code in locales:
        assert re.fullmatch(SUPPORTED_LANGUAGE_PATTERN, code), code
        ChatSessionCreate(language=code)
        ChatMessageRequest(message="hello", language=code)
        UserPreferenceUpdate(language=code)


def test_unknown_locale_rejected():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        ChatMessageRequest(message="hello", language="xx")
