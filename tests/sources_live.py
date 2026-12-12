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


if __name__ == '__main__':
    audit()
