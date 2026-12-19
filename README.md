# File Check · Human Cell OS Tools

**Did your collaborator receive the same file?** Compare two local copies or check a download against a trusted SHA-256 digest. File Check runs offline with the Python standard library.

[Try the demo](#one-digit-different) · [Read the source](file_check.py) · [Report a result](https://github.com/Jefflowfuleex/hcos-file-check/issues/new) · [中文简介](#中文简介)

![A,10 and A,11 are both part of 18-byte exports. Their digest prefixes differ.](assets/one-digit.svg)

## One digit different

From the repository folder, run the built-in demo. It uses invented rows in memory, so you can try it without your own files.

```sh
python -B file_check.py demo
```

Changing `A,10` to `A,11` leaves the byte count unchanged. Here are the results from the demo.

| Export | Bytes | SHA-256 prefix | Match with original |
| --- | ---: | --- | --- |
| Original | 18 | `dfb7b015c919` | Reference |
| Copy | 18 | `dfb7b015c919` | `true` |
| Revision | 18 | `38b89f17fc54` | `false` |

The JSON output includes the full 64-character digests. File Check compares both the byte counts and the full digests.

## Check a handoff

**Sender** — Run `digest` on a stable local copy. Share its `sha256` value through a trusted channel.

```sh
python -B file_check.py digest export.csv
```

**Recipient** — Replace the example digest below with the one you received. This example uses the original from the demo.

```sh
python -B file_check.py verify received.csv dfb7b015c9193f004c4cbea19175b66dfd044334169620fe27c75ad0a0089f40
```

**Have both files?** Compare them directly.

```sh
python -B file_check.py compare export.csv received.csv
```

| Exit code | Meaning |
| ---: | --- |
| `0` | Success. The demo also returns zero after showing the intentional mismatch. |
| `1` | The files or the expected digest differ. Check line endings and encoding before re-exporting. |
| `2` | Usage or input error. Check the paths, file stability and digest format. |

The program reads regular files in 1 MiB blocks. Its JSON omits file paths and contents. Sizes and digests can still reveal information about a file. A match supports a byte-level comparison. Author identity, scientific quality and the origin of the reference digest require separate review.

## Try it with your team

Run the demo on two operating systems and compare the results above. The [13 tests](test_file_check.py) also cover binary files, line endings, Unicode paths and malformed digests. Tested with Python 3.12 and 3.13.

```sh
python -B -m unittest -v
```

[Share feedback](https://github.com/Jefflowfuleex/hcos-file-check/issues/new) with your Python version, operating system, command and expected versus observed result. Use invented examples only. Keep private files, paths and digests out of public issues.

For a separate check of terminology and citation metadata, see [UL ARC Tools](https://github.com/Jefflowfuleex/ul-arc-tools).

## 中文简介

即使文件名和大小相同，内容也可能不同。File Check 在本机比较文件大小与完整的 SHA-256 摘要，也能用可信来源提供的摘要核对文件。运行上方演示即可查看一位数字改变后的结果，无需上传文件或安装第三方包。公开反馈请只使用虚构样例。

## Citation and permissions

Maintained by [Jeff Low](https://github.com/Jefflowfuleex), Singapore, as part of the Human Cell OS Tools series on research reproducibility.

Low, J. (2026). *Human Cell OS Tools — File Check* (version 1.0.0) [Computer software]. Include the revision you used. See [CITATION.cff](CITATION.cff).

Published for public inspection. **No open-source license is included.** Contact [Jeff Low](https://github.com/Jefflowfuleex) for reuse or distribution permissions.
