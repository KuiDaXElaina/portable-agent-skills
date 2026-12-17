---
name: windows-toolchain-pitfalls
description: "Diagnose Windows build and text failures involving PowerShell, batch files, Maven arguments, Unicode escapes or corrupted identifiers. Use when symptoms point to a tool boundary, not for routine Windows tasks."
---

# Windows toolchain diagnostics

## Isolate the first change
1. Identify the failing producer, transport and consumer. Record shell edition and version, executable, file format and expected value. Redact user paths and secrets.
2. Reproduce with synthetic data in an isolated directory. Include a non-ASCII character, a space in a path and a literal escape when relevant. Keep the original bytes untouched.
3. Compare bytes, decoded text, parsed values and displayed output separately. A display error alone does not justify rewriting a file.
4. Change one boundary. Retest through the original consumer. Report the verified scope and unknowns.

## Match symptoms to evidence

| Symptom | Possible cause | Action |
|---|---|---|
| A script breaks only in Windows PowerShell 5.1 | The parser reads BOM-less UTF-8 using a legacy code page | Inspect the bytes and engine. For confirmed UTF-8 scripts targeting 5.1, test a UTF-8 BOM on a copy. Follow the consumer contract for data files. |
| Text changes after a pipeline | Shell defaults or native process encoding differ | Check input and output independently. Specify the known encoding at both ends. Never infer a code page from the UI language. |
| A batch command fails at the first token | BOM, quoting or line ending mismatch | Compare a minimal ASCII CRLF fixture under cmd.exe. Check the target code page before preserving localized content. |
| Maven treats part of a property as a goal | The shell or wrapper split an argument | Pass each property as one quoted token. Test with a harmless value in a trusted project. |
| XML fails before the build starts | Invalid comment or declaration mismatch | Parse the file directly with an XML reader. Check comments for embedded double hyphens and compare the declaration with actual bytes. |
| A literal escape becomes a glyph | An extra decoding pass changed the value | Compare the serialized bytes with the parsed string. Use the format serializer once per layer. |
| Large numeric IDs change after a database read | Lossy conversion to a floating-point number | Compare decimal strings at the query, driver and JSON boundaries. Request strings before conversion and verify exact equality. |

## Read-only probes

Run only the relevant commands. Supply a trusted fixture path in `$path`. Do not dump file contents.

```powershell
$PSVersionTable.PSVersion
[System.Text.Encoding]::Default.WebName
[Console]::OutputEncoding.WebName
$bytes = [System.IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $path).ProviderPath)
$hasUtf8Bom = $bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191
$strict = [System.Text.UTF8Encoding]::new($false, $true)
$null = $strict.GetString($bytes)
$hasUtf8Bom
```

Treat a decoding exception as invalid UTF-8 for this input. Successful decoding alone cannot establish the intended encoding. Limit this probe to small fixtures.
