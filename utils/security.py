import re
import unicodedata
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


_SLUG_RE = re.compile(r'[^a-z0-9]+')
MOSCOW = ZoneInfo('Europe/Moscow')


def slugify(text: str) -> str:
    """Транслитерация + slug."""
    text = _transliterate(text)
    text = text.lower().strip()
    text = _SLUG_RE.sub('-', text)
    return text.strip('-')[:200] or 'event'


_TRANSLIT = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
    'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
    'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
    'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
}


def _transliterate(text: str) -> str:
    return ''.join(_TRANSLIT.get(c, c) for c in text.lower())


def unique_slug(base: str, exists_fn) -> str:
    """Генерирует уникальный slug через exists_fn(slug) -> bool."""
    slug = slugify(base)
    candidate = slug
    i = 2
    while exists_fn(candidate):
        candidate = f'{slug}-{i}'
        i += 1
    return candidate


def normalize_dt(dt):
    """Normalize stored datetimes to aware UTC (naive legacy values assumed UTC)."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_dt(value: str):
    """Parse datetime-local as Moscow local time, then store as UTC."""
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=MOSCOW)
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None
