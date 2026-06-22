# csv2json-cli

Convert a CSV file with a header row into a JSON array, and optionally mirror the same rows into sqlite.

## Quick start

```
python csv2json.py rows.csv --out rows.json
```

Input `rows.csv`:

```
name,shell
ada,bash
lin,zsh
```

Output `rows.json`:

```
[{"name": "ada", "shell": "bash"}, {"name": "lin", "shell": "zsh"}]
```

## Flags

| Flag | Default | Meaning |
| --- | --- | --- |
| `source` | required | CSV file with a header row |
| `--out PATH` | stdout | write the JSON here instead of printing it |
| `--indent N` | none | pretty-print with N spaces |
| `--encoding NAME` | utf-8 | text encoding used to read the CSV |
| `--sqlite PATH` | off | mirror the rows into this sqlite file |
| `--table NAME` | rows | table name used by `--sqlite` |

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | conversion finished |
| 2 | bad input: missing file, blank header, duplicate header, extra columns |

## Sqlite mirror

`--sqlite rows.db --table shells` drops and recreates the table, then inserts every row as TEXT columns named after the header. Header names must be plain identifiers; anything else is rejected before the database is touched.

## Tests

```
python -m unittest discover -s tests
```
