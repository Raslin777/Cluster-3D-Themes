"""Validate themes/*.json and packs/*.json and generate catalog.json with exact SHA-256 hashes.

A pack is a theme with pictures of its own, which the app downloads with it. Packs have their own
list in the catalog. Apps before 0.19.0 do not read it, so they never install one they cannot draw.
"""
from pathlib import Path
import hashlib
import json
import re
import zlib

ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = ROOT / 'themes'
PACKS_DIR = ROOT / 'packs'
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


def fill_assets(path):
    """Write the size and hash of every picture into the pack's theme file."""
    text = path.read_bytes().decode('utf-8')
    for asset in json.loads(text)['assets']:
        file = ROOT / asset['file']
        if not file.resolve().is_relative_to(PACKS_DIR / path.stem):
            raise ValueError(f'{path.name}: {asset["file"]} is outside its folder')
        data = file.read_bytes()
        zlib.decompress(data)
        line = re.compile(r'("file": "%s", )"bytes": \d+, "sha256": "[a-f0-9]*"' % re.escape(asset['file']))
        text, n = line.subn(r'\g<1>"bytes": %d, "sha256": "%s"' % (len(data), hashlib.sha256(data).hexdigest()), text)
        if n != 1:
            raise ValueError(f'{path.name}: write each asset on one line as name, file, bytes, sha256')
    path.write_bytes(text.encode('utf-8'))


def list_themes(folder):
    entries = []
    for p in sorted(folder.glob('*.json')):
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
            'file': folder.name + '/' + p.name,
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
    return entries


def main():
    entries = list_themes(THEMES_DIR)
    for p in sorted(PACKS_DIR.glob('*.json')):
        fill_assets(p)
    packs = list_themes(PACKS_DIR)
    for e in packs:
        data = json.loads((ROOT / e['file']).read_text(encoding='utf-8'))
        e.update(style=data['features']['style'], needs=data['needs'], assets=data['assets'])

    catalog = {
        'schema': 'cluster3d-catalog-v1',
        'name': 'Cluster 3D Official Themes',
        'description': 'BMW iDrive 7 themes. Grand Touring is a download for Cluster 3D 0.19.0 or later. Chicane Pro needs Cluster 3D 0.22.0 or later, Crystal Deck Nav 0.18.0, Pacific GT 0.17.0, Classic Black 0.16.0, Crystal Deck 0.15.0, Crystal 0.14.1 and Alpine GT 2.4.1 needs 0.13.8.',
        'themes': entries,
        'packs': packs,
    }
    CATALOG_FILE.write_text(json.dumps(catalog, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'Generated {CATALOG_FILE} with {len(entries)} themes and {len(packs)} packs:')
    for e in entries + packs:
        print(f'  - {e["id"]} v{e["version"]} ({e["bytes"]} B, sha256:{e["sha256"][:12]}...)')


if __name__ == '__main__':
    main()
