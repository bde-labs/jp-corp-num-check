A saved Japanese corporate number is 13 digits whose first digit is fixed by weights 1 and 2 from the right.

[![Checks](https://github.com/bde-labs/jp-corp-num-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/jp-corp-num-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/jp-corp-num-check jp-corp-num-check samples/clean.txt
pipx install git+https://github.com/bde-labs/jp-corp-num-check
python3 -B -m jp_corp_num_check samples/clean.txt
```

```text
jp-corp 8700110005901
```

The failing sample prints:

```text
error bad-check
```

## What it checks

The file holds one token. One trailing line feed is optional. The token is 13 ASCII digits. The first digit is the check digit. The other 12 are counted from the right, starting at 1. Odd positions are added. Even positions are added and that sum is multiplied by 2. The check digit is 9 minus the remainder from dividing by 9. A remainder of 0 keeps check digit 9.

The published base 700110005901 has even sum 13 and odd sum 11. The total is 37. The remainder is 1, and the check digit is 8.

A space, a hyphen, a leading T, or any other non-digit is rejected. The tool does not remove grouping characters.

## Scope and non-goals

The tool reads one saved file or standard input. It does not contact a register, resolve a name, or accept an invoice prefix. It does not count positions from the left and it does not reduce a doubled digit to a single digit.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.
