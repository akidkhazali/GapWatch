import unittest

import gap_backfill as backfill


class TickerBoundaryTests(unittest.TestCase):
    def test_date_specific_request_keeps_canonical_identity(self):
        calls = []

        def request(endpoint, params):
            calls.append(params['symbols'])
            yield {endpoint: {s: [s] for s in params['symbols'].split(',')}}

        wrapped = backfill.mapped_provider_request(
            request, {'VMRK': 'VMRK'}, {'2026-08-17': {'VMRK': 'EQR'}})
        for day, alias in [('2026-08-17', 'EQR'), ('2026-08-18', 'VMRK')]:
            pages = list(wrapped('bars', {'start': day + 'T00:00:00-04:00', 'symbols': 'VMRK,SPY'}))
            self.assertEqual(pages, [{'bars': {'VMRK': [alias], 'SPY': ['SPY']}}])
        self.assertEqual(calls, ['EQR,SPY', 'VMRK,SPY'])

    def test_skydance_prior_close_and_same_day_quotes_use_different_symbols(self):
        calls = []

        def request(endpoint, params):
            calls.append((endpoint, params['symbols']))
            yield {endpoint: {params['symbols']: ['synthetic']}}

        wrapped = backfill.mapped_provider_request(
            request, {'SKYD': 'SKYD'}, {'2026-10-05': {'SKYD': 'PSKY'}})
        for day, endpoint in [('2026-10-05', 'bars'), ('2026-10-06', 'quotes')]:
            self.assertEqual(list(wrapped(endpoint, {
                'start': day + 'T00:00:00-04:00', 'symbols': 'SKYD',
            })), [{endpoint: {'SKYD': ['synthetic']}}])
        self.assertEqual(calls, [('bars', 'PSKY'), ('quotes', 'SKYD')])
