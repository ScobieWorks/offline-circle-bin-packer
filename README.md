# Offline Circle Bin Packer

A lightweight, offline command‑line tool that packs a list of circles into a sheet of fixed width and unlimited length using a deterministic bottom‑left greedy heuristic.  It is intended for makers, hobby CNC operators, and small fabrication shops that need a quick 2‑D packing plan without any network or external services.

## Features

* **Deterministic packing** – circles are placed in the order given, always at the lowest possible `y` and the smallest `x` that keeps the circle inside the sheet and non‑overlapping.
* **Simple input** – a CSV file containing one radius per line.  Empty or non‑numeric rows are ignored.
* **Optional JSON report** – supply `--json-output` to write a machine‑readable report.
* **Pure Python 3.11+** – no third‑party dependencies.
* **No side effects** – the tool never writes outside the paths explicitly requested.

## Installation

The project is a single Python file.  Copy `offline_circle_bin_packer.py` to a directory on your `PATH` or run it with `python -m offline_circle_bin_packer`.

## Usage

```bash
$ python offline_circle_bin_packer.py \
    --width 10.0 \
    --max-height 15.0 \
    --input radii.csv \
    --json-output report.json
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--width` | float | yes | Sheet width in the same units as the radii.
| `--max-height` | float | yes | Maximum allowed height of the packed layout.
| `--input` | path | yes | Path to a CSV file containing one radius per line.
| `--json-output` | path | optional | If supplied, a JSON file is written with the packing result.

### Output

The tool prints a plain‑text summary to `stdout`:

```
Success: True
Total height used: 2.000000
Circles:
  x=1.000000 y=1.000000 r=1.000000
  x=3.000000 y=1.000000 r=1.000000
  x=5.000000 y=1.000000 r=1.000000
```

If `--json-output` is given, the file contains:

```json
{
  "success": true,
  "total_height": 2.0,
  "circles": [
    {"x": 1.0, "y": 1.0, "r": 1.0},
    {"x": 3.0, "y": 1.0, "r": 1.0},
    {"x": 5.0, "y": 1.0, "r": 1.0}
  ]
}
```

### Example

Create a file `radii.csv`:

```
1
1
1
```

Run the tool:

```bash
$ python offline_circle_bin_packer.py \
    --width 10 \
    --max-height 10 \
    --input radii.csv
```

You will see the summary above.

## Algorithm

The algorithm follows the classic *bottom‑left* heuristic:

1. **Candidate y positions** – start with `0`.  For each already placed circle, add the height of that circle plus the new circle’s radius (`y + r + r_new`).  Sort these candidates.
2. **For each candidate y** – if the circle would exceed `max_height`, skip.
3. **Candidate x positions** – start with `0`.  For each already placed circle, add the circle’s radius plus the new radius (`x + r + r_new`).  Sort these candidates.
4. **For each candidate x** – if the circle would exceed the sheet width, skip.  Check overlap with all placed circles; if none, place the circle.
5. If no placement is found for any candidate y, the packing is infeasible.

The algorithm is deterministic and runs in `O(n²)` time for `n` circles.

## Testing

Run the unit tests with:

```bash
$ python -m unittest discover -s tests -v
```

The tests cover:

* Successful packing of a small set of circles.
* Detection of infeasible layouts.
* Correct JSON report generation.
* Handling of empty and non‑numeric CSV rows.

## License

This project is released under the MIT license.


## Installation

```bash
pip install git+https://github.com/ScobieWorks/offline-circle-bin-packer.git
```


## Command-line usage

```bash
offline-circle-bin-packer --help
```

## Limitations
<!-- generated-limitations:9fe66764776247d458905b4daa4baba39e283a46e56cd53bbe0ed3f3e68f7662 -->
- The CLI parser in `offline_circle_bin_packer.py` requires an explicit `--width` argument.
- The CLI parser in `offline_circle_bin_packer.py` requires an explicit `--max-height` argument.
- The CLI parser in `offline_circle_bin_packer.py` requires an explicit `--input` argument.
<!-- /generated-limitations -->
