"""Public schema checks, separate from simulated tests."""
import json
import positioning
from build import TODAY, fetch


def audit():
    metadata = json.loads(fetch('https://publicreporting.cftc.gov/api/views/gpe5-46if.json'))
    fields = {r['fieldName'] for r in metadata['columns']}
    missing = set(positioning.FIELDS) - fields
    print('::notice::CFTC ' + metadata['name'] + ' ' + str(sorted(f for f in fields if 'nonrept_positions' in f)))
    assert not missing, missing
    rows = json.loads(fetch(positioning.query(TODAY)))
    data = positioning.calculate(rows, TODAY)
    print('::notice::CFTC series ' + str({k: (len(a), a[-1]['date']) for k,a in data.items()}))
    assert len(data['cotGap']) >= 250
    for row in data['cotGap']:
        assert 0 <= row['managers'] <= 100 and 0 <= row['small'] <= 100
        assert row['value'] == row['managers'] - row['small']
        assert row['funds'] is None or 0 <= row['funds'] <= 100
    print('::notice::Latest CFTC proxy ' + str(data['cotGap'][-1]))

    history = data['positioning']
    assert len(history) >= 250
    for row in history:
        a, b, v = row['managers'], row['small'], row['vix']
        assert row['value'] == sum(row['parts'])
        assert abs(row['value'] - (.8 * (a-b) + .2 * (100-2*v))) < 1e-10
    print('::notice::Latest positioning ' + str(history[-1]))
    # Reproducible one-year audit of public weekly model inputs (no provider credentials).
    audit_rows = [[r['date'], r['managers'], r['small'], r['vix']] for r in history[-53:]]
    print('::notice::CFTC 1Y [date,A,B,V] ' + json.dumps(audit_rows))


if __name__ == '__main__':
    audit()
    from tests.fundamental_sources import review
    review()
