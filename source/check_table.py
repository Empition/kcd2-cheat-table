#!/usr/bin/env python3
"""Checks that the published table holds exactly what this source makes. The packed file is compared after unpacking,
because different computers may compress the same content differently."""
import io, os, re, subprocess, sys, tempfile, zipfile
here = os.path.dirname(os.path.abspath(__file__))
def parts(path):
    text = open(path, encoding="utf-8").read()
    packed = re.search(r'PAK = "([0-9a-f]+)"', text)
    z = zipfile.ZipFile(io.BytesIO(bytes.fromhex(packed[1])))
    return text.replace(packed[1], ""), {n: z.read(n) for n in z.namelist()}
with tempfile.TemporaryDirectory() as d:
    subprocess.check_call([sys.executable, os.path.join(here, "make_table.py"), d])
    new = parts(os.path.join(d, "KCD2-GameModHelper.CT"))
old = parts(os.path.join(here, "..", "KCD2-GameModHelper.CT"))
if new != old: sys.exit("DIFFERENT: the table was not made from this source")
print("identical:", ", ".join(old[1]))
