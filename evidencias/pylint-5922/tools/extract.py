"""Extract the python sourcecode blocks of an rst file into numbered files."""
import pathlib, sys, textwrap
text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").replace("\r\n", "\n")
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
lines = text.split("\n"); i = 0; n = 0
while i < len(lines):
    if lines[i].strip() == ".. sourcecode:: python":
        i += 2; block = []
        while i < len(lines) and (lines[i].startswith("  ") or lines[i] == ""):
            block.append(lines[i]); i += 1
        n += 1
        (out / f"example{n}.py").write_text(textwrap.dedent("\n".join(block)).strip() + "\n", encoding="utf-8")
    else:
        i += 1
print(n, "blocks")
