import argparse
import csv
import json
from pathlib import Path
from typing import List, Tuple
Circle = Tuple[float, float, float]

def parse_radii(csv_path: Path) -> List[float]:
    radii: List[float] = []
    with csv_path.open(newline='') as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            try:
                r = float(row[0])
                if r < 0:
                    continue
                radii.append(r)
            except ValueError:
                continue
    return radii

def circles_overlap(c1: Circle, c2: Circle) -> bool:
    dx = c1[0] - c2[0]
    dy = c1[1] - c2[1]
    dist_sq = dx * dx + dy * dy
    rsum = c1[2] + c2[2]
    return dist_sq < rsum * rsum - 1e-12

def pack_circles(width: float, max_height: float, radii: List[float]) -> Tuple[bool, List[Circle]]:
    placed: List[Circle] = []
    for r in radii:
        # start candidates at radius to keep circles inside sheet
        y_candidates = [r]
        for cx, cy, cr in placed:
            y_candidates.append(cy + cr + r)
        y_candidates.sort()
        placed_this: Circle | None = None
        for y in y_candidates:
            if y + r > max_height + 1e-12:
                continue
            x_candidates = [r]
            for px, py, pr in placed:
                x_candidates.append(px + pr + r)
            x_candidates.sort()
            for x in x_candidates:
                if x + r > width + 1e-12:
                    continue
                ok = True
                for px, py, pr in placed:
                    dx = x - px
                    dy = y - py
                    if dx * dx + dy * dy < (r + pr) * (r + pr) - 1e-12:
                        ok = False
                        break
                if ok:
                    placed_this = (x, y, r)
                    break
            if placed_this:
                break
        if not placed_this:
            return (False, placed)
        placed.append(placed_this)
    return (True, placed)

def write_report(result_path: Path, report: dict):
    with open(result_path, 'w', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)

def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline circle bin packer')
    parser.add_argument('--width', type=float, required=True, help='Sheet width')
    parser.add_argument('--max-height', type=float, required=True, help='Maximum allowed height')
    parser.add_argument('--input', type=Path, required=True, help='CSV file with radii')
    parser.add_argument('--json-output', type=Path, help='Optional JSON output file')
    args = parser.parse_args(argv)
    radii = parse_radii(args.input)
    success, placed = pack_circles(args.width, args.max_height, radii)
    total_height = 0.0
    if success and placed:
        total_height = max((y + r for _, y, r in placed))
    else:
        placed = []
    report = {'success': success, 'total_height': total_height, 'circles': [{'x': x, 'y': y, 'r': r} for x, y, r in placed]}
    if args.json_output:
        write_report(args.json_output, report)
    print(f'Success: {success}')
    print(f'Total height used: {total_height:.6f}')
    print('Circles:')
    for c in report['circles']:
        print(f"  x={c['x']:.6f} y={c['y']:.6f} r={c['r']:.6f}")
    return 0
if __name__ == '__main__':
    main()
