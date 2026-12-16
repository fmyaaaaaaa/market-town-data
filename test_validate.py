import copy
import json
import os
import unittest

from validate import validate

HERE = os.path.dirname(os.path.abspath(__file__))


def sample():
    with open(os.path.join(HERE, 'town-state.json'), encoding='utf-8') as f:
        return json.load(f)


class ValidateTest(unittest.TestCase):
    def test_sample_is_valid(self):
        self.assertEqual(validate(sample()), [])

    def test_missing_company(self):
        doc = sample()
        del doc['companies']['tel']
        self.assertTrue(validate(doc))

    def test_unknown_trend(self):
        doc = sample()
        doc['companies']['toyota']['trend'] = 'moon'
        self.assertTrue(validate(doc))

    def test_unknown_event(self):
        doc = sample()
        doc['companies']['toyota']['event'] = 'party'
        self.assertTrue(validate(doc))

    def test_long_line(self):
        doc = sample()
        doc['residents']['akari']['lines'] = ['あ' * 91]
        self.assertTrue(validate(doc))

    def test_too_many_lines(self):
        doc = sample()
        doc['residents']['akari']['lines'] = ['一', '二', '三', '四', '五']
        self.assertTrue(validate(doc))

    def test_empty_lines(self):
        doc = sample()
        doc['residents']['akari']['lines'] = []
        self.assertTrue(validate(doc))

    def test_timestamp_needs_utc_seconds(self):
        for bad in ('2026-12-16 08:00:00', '2026-12-16T08:00:00+09:00', '2026-12-16T08:00:00.5Z'):
            doc = sample()
            doc['generatedAt'] = bad
            self.assertTrue(validate(doc), bad)

    def test_future_timestamp(self):
        doc = sample()
        doc['generatedAt'] = '2099-01-01T00:00:00Z'
        self.assertTrue(validate(doc))

    def test_schema_version_bool(self):
        doc = sample()
        doc['schemaVersion'] = True
        self.assertTrue(validate(doc))

    def test_entry_not_object(self):
        doc = sample()
        doc['companies']['toyota'] = 'up'
        self.assertTrue(validate(doc))

    def test_not_newer_than_previous(self):
        doc = sample()
        doc['generatedAt'] = '2026-12-01T08:00:00Z'
        self.assertTrue(validate(doc, previous='2026-12-01T08:00:00Z'))
        self.assertFalse(validate(doc, previous='2026-11-30T08:00:00Z'))

    def test_bad_weather(self):
        doc = sample()
        doc['districts']['monozukuri']['weather'] = 'snow'
        self.assertTrue(validate(doc))

    def test_long_headline(self):
        doc = sample()
        doc['districts']['monozukuri']['headline'] = 'あ' * 21
        self.assertTrue(validate(doc))


if __name__ == '__main__':
    unittest.main()
