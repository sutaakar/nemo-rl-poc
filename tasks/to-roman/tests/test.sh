#!/bin/bash
set -e

if [ ! -f /workspace/solution.py ]; then
    echo '{"reward": 0.0, "reason": "solution.py not found"}' > /logs/verifier/reward.json
    exit 0
fi

cd /workspace
python3 -c "
from solution import to_roman
tests = [
    (1, 'I'), (4, 'IV'), (9, 'IX'), (14, 'XIV'), (40, 'XL'),
    (58, 'LVIII'), (90, 'XC'), (399, 'CCCXCIX'), (400, 'CD'),
    (900, 'CM'), (1994, 'MCMXCIV'), (3999, 'MMMCMXCIX'),
]
passed = sum(1 for n, expected in tests if to_roman(n) == expected)
total = len(tests)
reward = passed / total
print(f'Passed {passed}/{total} tests, reward={reward}')
import json
with open('/logs/verifier/reward.json', 'w') as f:
    json.dump({'reward': reward, 'passed': passed, 'total': total}, f)
"
