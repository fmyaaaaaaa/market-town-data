"""town-state.json を配信前に確かめる。

使い方: python3 validate.py town-state.json
問題がなければ何も出さずに 0 で終わる。問題があれば一覧を出して 1 で終わる。
名前の一覧はアプリの App/Resources/district_monozukuri.json と合わせること。
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone

DISTRICTS = {'monozukuri'}
COMPANIES = {'toyota', 'sony', 'tel'}
RESIDENTS = {'akari', 'gen'}
TRENDS = {'up', 'down', 'flat'}
WEATHERS = {'sunny', 'cloudy', 'rain'}
EVENTS = {None, 'earnings'}
MAX_LINE = 90
MAX_LINES = 4
MAX_HEADLINE = 20
TIMESTAMP = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')
# アプリは今より1日以上先の日付をはねる。配信前はもっと厳しく1時間で止める
MAX_FUTURE = timedelta(hours=1)


def _keys(errors, section, got, expected):
    if not isinstance(got, dict):
        errors.append('%s がない' % section)
        return False
    if set(got) != expected:
        errors.append('%s の名前が違う: %s' % (section, sorted(set(got) ^ expected)))
    return True


def validate(doc):
    errors = []
    if doc.get('schemaVersion') != 1:
        errors.append('schemaVersion は 1')
    stamp = str(doc.get('generatedAt', ''))
    if not TIMESTAMP.match(stamp):
        errors.append('generatedAt は 2026-12-16T08:00:00Z の形(UTC、秒まで)')
    elif datetime.strptime(stamp, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc) > datetime.now(timezone.utc) + MAX_FUTURE:
        errors.append('generatedAt が今より先になっている')

    districts = doc.get('districts')
    if _keys(errors, 'districts', districts, DISTRICTS):
        for key, d in districts.items():
            if d.get('weather') not in WEATHERS:
                errors.append('%s の weather が不正' % key)
            headline = d.get('headline')
            if not isinstance(headline, str) or not 1 <= len(headline) <= MAX_HEADLINE:
                errors.append('%s の headline は1〜%d文字' % (key, MAX_HEADLINE))

    companies = doc.get('companies')
    if _keys(errors, 'companies', companies, COMPANIES):
        for key, c in companies.items():
            if c.get('trend') not in TRENDS:
                errors.append('%s の trend が不正' % key)
            if c.get('event') not in EVENTS:
                errors.append('%s の event が不正' % key)

    residents = doc.get('residents')
    if _keys(errors, 'residents', residents, RESIDENTS):
        for key, r in residents.items():
            lines = r.get('lines')
            if not isinstance(lines, list) or not 1 <= len(lines) <= MAX_LINES:
                errors.append('%s の lines は1〜%d個' % (key, MAX_LINES))
                continue
            for line in lines:
                if not isinstance(line, str) or not 1 <= len(line) <= MAX_LINE:
                    errors.append('%s のセリフは1〜%d文字: %r' % (key, MAX_LINE, line))
    return errors


def main(path):
    with open(path, encoding='utf-8') as f:
        doc = json.load(f)
    errors = validate(doc)
    for e in errors:
        print('NG:', e)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
