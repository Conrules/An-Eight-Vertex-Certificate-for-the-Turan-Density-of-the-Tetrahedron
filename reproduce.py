"""Replay the unmodified, offline certificates distributed with this paper."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
BUNDLES = {
    "main": ("Erdos500_upper19.zip", "557ab1fd9daa032aa9fc2bd1965d44344c54cabcb62774beeb1fc4fe0821d083"),
    "links": ("Erdos500_cross19.zip", "f561a9d7ee9bca147094b157d202ccbdda6b9c4ab1119412612e6d93616c49e7"),
    "witness": ("Erdos500_flags19.zip", "3714a8cce2795a6a8cd2bc32e45d17419c032532369aaf2489b38b9bf65c753a"),
}

def verify(which, commands):
    name, digest = BUNDLES[which]
    path = HERE / "certificates" / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Digest mismatch: {path}")
    print("SHA256", digest, name, flush=True)
    with tempfile.TemporaryDirectory(prefix="turan-", dir=HERE) as tmp:
        with zipfile.ZipFile(path) as archive:
            archive.extractall(tmp)
        for cmd in commands:
            print("Executing", *cmd, flush=True)
            subprocess.run([sys.executable, "-B", "-X", "utf8", "-u", *cmd],
                           cwd=tmp, check=True)
    print("PASS", which, flush=True)

def main():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("mode", choices=("replay", "rebuild", "complete", "appendix", "all"))
    mode = args.parse_args().mode
    if mode != "appendix":
        extra = {"complete": ["--complete"], "all": ["--complete"],
                 "replay": [], "rebuild": ["--rebuild"]}[mode]
        verify("main", [["run19.py", *extra]])
    if mode in ("all", "appendix"):
        verify("links", [["verify18.py", "in5", "0"], ["jointorbit19.py"],
                         ["orbitreview19.py"]])
        verify("witness", [["pins19.py"]])

if __name__ == "__main__":
    main()
