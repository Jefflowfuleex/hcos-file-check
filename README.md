# Human Cell OS Tools · File Check

**Two exports can have the same name and the same size while containing different values.** File Check compares local files by size and SHA-256. It also checks a file against a reference digest supplied by a collaborator.

A standalone Python example by [Jeff Low](https://github.com/Jefflowfuleex), Singapore. Part of the Human Cell OS Tools series on research reproducibility.

[Source](file_check.py) · [13 tests](test_file_check.py) · [Citation](CITATION.cff)

## Try the example

Run these commands from the folder containing the two Python files. Tested with Python 3.12 and 3.13. The standard library is sufficient.

```sh
python -B file_check.py demo
python -B -m unittest -v
```

The demo creates three invented records in memory. In the revision, a single digit changes from 10 to 11.

| Export | Bytes | First 12 characters of SHA-256 | Match with original |
| --- | ---: | --- | --- |
| Original | 18 | `dfb7b015c919` | Reference |
| Copy | 18 | `dfb7b015c919` | Yes |
| Revision | 18 | `38b89f17fc54` | No |

The tool compares all 64 hexadecimal characters. Only this table abbreviates them.

## Check your own files

```sh
python -B file_check.py digest first.csv
python -B file_check.py compare first.csv second.csv
python -B file_check.py verify first.csv dfb7b015c9193f004c4cbea19175b66dfd044334169620fe27c75ad0a0089f40
```

Replace the example names and digest with your own. The last example uses the digest of the invented original. Use a trusted reference and stable local files. A line ending or encoding change can change the digest.

The commands return JSON. Exit code 0 means success, 1 indicates a comparison mismatch, and 2 indicates a usage or input error. Demo mode returns 0 when it completes both examples, including the intentional difference.

## Scope

The program reads files in 1 MiB blocks, works offline and omits paths and contents from its JSON. Treat digests and sizes as information about your files. A match supports a byte-level comparison. Scientific quality, author identity and the origin of the reference digest require separate review.

## Citation and permissions

Low, J. (2026). *Human Cell OS Tools — File Check* (version 1.0.0) [Computer software]. See [CITATION.cff](CITATION.cff).

Published for public inspection. No open-source license is included. For reuse or distribution permissions, contact [Jeff Low](https://github.com/Jefflowfuleex).
