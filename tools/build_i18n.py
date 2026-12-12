"""מטמיע את i18n/en.json בתוך index.html (לא חובה להריץ, רק אחרי עריכת תרגומים).
שימוש: python3 tools/build_i18n.py"""
import json, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
en = json.loads((root / 'i18n' / 'en.json').read_text(encoding='utf-8'))
js = json.dumps(en, ensure_ascii=False).replace('<', '\\u003c')
p = root / 'index.html'
s = p.read_text(encoding='utf-8')
s, n = re.subn(r'<script type="application/json" id="i18nEN">.*?</script>',
               lambda m: '<script type="application/json" id="i18nEN">' + js + '</script>', s, count=1, flags=re.S)
assert n == 1, 'i18nEN block not found'
p.write_text(s, encoding='utf-8')
print('embedded', len(en), 'strings')
