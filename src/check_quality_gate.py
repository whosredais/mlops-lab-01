"""Fail the CI job if the test F1 does not reach the configured threshold."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_quality_gate(metrics_path: Path, threshold: float) -> float:
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError('Le seuil F1 doit être un nombre fini entre 0 et 1.')
    metrics = json.loads(metrics_path.read_text(encoding='utf-8'))
    f1 = metrics['f1']
    if isinstance(f1, bool) or not isinstance(f1, (int, float)):
        raise ValueError('La métrique f1 doit être numérique.')
    if not math.isfinite(f1) or not 0 <= f1 <= 1:
        raise ValueError('La métrique f1 doit être finie et comprise entre 0 et 1.')
    print(f'F1 = {f1:.4f}')
    print(f'Seuil = {threshold:.4f}')
    if f1 < threshold:
        raise SystemExit('Quality Gate FAILED')
    print('Quality Gate PASSED')
    return float(f1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metrics', type=Path, default=ROOT / 'reports' / 'metrics.json')
    args = parser.parse_args()
    try:
        check_quality_gate(args.metrics, float(os.environ['F1_THRESHOLD']))
    except (KeyError, ValueError, OSError) as exc:
        parser.exit(1, f'Quality Gate ERROR: {exc}\n')
