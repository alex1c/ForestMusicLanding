"""Scoped deployment: add only Nonogram to reviewed live index, keep other drafts local."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def merge(live: bytes, baseline: bytes, card: str) -> bytes:
    if hashlib.sha256(live).digest() != hashlib.sha256(baseline).digest():
        raise ValueError('Live index changed since review; stop and review new baseline')
    text = live.decode('utf-8')
    if '/privacy/nonogram/' in text or text.count('</ul>') != 1:
        raise ValueError('Unexpected index structure or Nonogram already present')
    if 'href="/privacy/nonogram/"' not in card or card.count('<li>') != 1:
        raise ValueError('Expected exactly one Nonogram card')
    marker = '\t\t\t\t</ul>'
    if marker not in text:
        raise ValueError('Reviewed insertion point missing')
    return text.replace(marker, card + marker, 1).encode('utf-8')


if __name__ == '__main__':
    baseline = (ROOT / '.github/deploy/nonogram-privacy-index-baseline.html').read_bytes()
    card = (ROOT / '.github/deploy/nonogram-privacy-card.html').read_text(encoding='utf-8')
    assert card in (ROOT / 'public/privacy/index.html').read_text(encoding='utf-8')
    with urlopen('https://forest-music.ru/privacy/', timeout=30) as response:
        assert response.status == 200
        live = response.read()
    result = merge(live, baseline, card)
    (ROOT / 'dist/privacy/index.html').write_bytes(result)
    print('PASS: scoped index adds only Nonogram; SHA256', hashlib.sha256(result).hexdigest())
