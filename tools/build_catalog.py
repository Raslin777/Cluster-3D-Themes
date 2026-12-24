"""Validate all themes/*.json and generate catalog.json with exact SHA-256 hashes."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = ROOT / 'themes'
CATALOG_FILE = ROOT / 'catalog.json'

REQUIRED_KEYS = ('schema', 'id', 'name', 'author', 'version', 'palette', 'camera', 'materials')


def validate_theme(data, path):
    for k in REQUIRED_KEYS:
        if k not in data:
            raise ValueError(f'{path.name}: missing required key "{k}"')
    if data['schema'] != 'cluster3d-theme-v1':
        raise ValueError(f'{path.name}: unsupported schema "{data["schema"]}"')
    if not isinstance(data['id'], str) or not data['id']:
        raise ValueError(f'{path.name}: invalid id')


def main():
    entries = []
    for p in sorted(THEMES_DIR.glob('*.json')):
        raw = p.read_bytes()
        data = json.loads(raw.decode('utf-8'))
        validate_theme(data, p)
        sha = hashlib.sha256(raw).hexdigest()
        entries.append({
            'id': data['id'],
            'name': data['name'],
            'author': data['author'],
            'version': data['version'],
            'description': data.get('description', ''),
            'file': 'themes/' + p.name,
            'bytes': len(raw),
            'sha256': sha,
        })

        preview = ROOT / 'previews' / (p.stem + '.png')
        if preview.is_file():
            image = preview.read_bytes()
            if not image.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError(f'{preview.name}: invalid PNG')
            entries[-1].update(preview='previews/' + preview.name,
                               previewSha256=hashlib.sha256(image).hexdigest(),
                               previewBytes=len(image))

    catalog = {
        'schema': 'cluster3d-catalog-v1',
        'name': 'Cluster 3D Official Themes',
        'description': 'BMW iDrive 7 themes. Crystal Deck Nav needs Cluster 3D 0.18.0 or later, Pacific GT 0.17.0, Classic Black 0.16.0, Crystal Deck 0.15.0, Crystal 0.14.1 and Alpine GT 2.4.1 needs 0.13.8.',
        'themes': entries,
    }
    CATALOG_FILE.write_text(json.dumps(catalog, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'Generated {CATALOG_FILE} with {len(entries)} themes:')
    for e in entries:
        print(f'  - {e["id"]} v{e["version"]} ({e["bytes"]} B, sha256:{e["sha256"][:12]}...)')


if __name__ == '__main__':
    main()
