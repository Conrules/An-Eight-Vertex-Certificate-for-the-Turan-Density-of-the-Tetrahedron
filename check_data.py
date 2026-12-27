"""Check the numerical summaries and the provenance of the saved host arrays.

This quick check is separate from the mathematical verifiers in reproduce.py.
"""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
import json
import numpy as np

from reproduce import BUNDLES, HERE


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    for name, expected in BUNDLES.values():
        assert sha256((HERE / "certificates" / name).read_bytes()).hexdigest() == expected
    with (HERE / "certificates" / BUNDLES["main"][0]).open("rb") as fh, ZipFile(fh) as z:
        raw = z.read("certificate19.json")
        assert sha256(raw).hexdigest() == "f8de1facf4918864158a1382623e3fa1927dae6a6b273338c0884f04b328a001"
        cert = json.loads(raw)
        old_name, = [n for n in z.namelist() if n.endswith("/cert_spread.json")]
        old = json.loads(z.read(old_name))
        raw_arrays = z.read("host18_full.npz")
        coeff_name, = [n for n in z.namelist() if n.endswith("/cert.json")]
        inner = json.loads(z.read(coeff_name))
        unit = inner["degree_denominator"]
        assert unit == 10**12
        # Absent representatives have W_6 = 1.
        weights = [F(1)] + [F(unit + sum(row), unit) for row in inner["by_six"].values()]
        M = max(weights)
        assert min(weights) == F("0.768402843822") and M == F("1.182347555311")
    c = F(3480375148871, 6250000000000)
    b = F(27843069, 50000000)
    assert F(old["top"]) == b and F(old["discount"]) == b - c
    # The original verifiers call u the upper bound. It is U_0 in the paper.
    u = c - F(cert["decrement"])
    t0 = c - F(cert["range0"], 10**9)
    assert F(5, 9) < t0 == F("0.55685803381936") < u < c < b
    assert u == F(27842926244799, 50000000000000) == F("0.55685852489598")
    assert u - F(5, 9) == F(586336203191, 450000000000000)
    assert F("0.557073") - u == F("0.00021447510402")
    assert len(cert["change"]) == len(old["groups"]) == 44
    assert sum(x != 0 for x in cert["change"]) == 41
    assert all(0 <= x + y <= 10**14 for x, y in zip(old["groups"], cert["change"]))
    assert [len(x) for x in cert["witness"]] == [117] * 15
    assert len(cert["five19"]) == 23 and sum(map(len, cert["five19"])) == 2342
    assert len(cert["degree"]) == 63 and max(map(abs, cert["degree"])) < 2 * 10**11
    counts, masses = Counter(), Counter()
    for row, weight in cert["cuts"]:
        kind = row["kind"]
        assert weight > 0
        counts[kind] += 1
        masses[kind] += weight
        if kind.startswith("sq"):
            assert max(abs(x) for _, x in row["val"]) <= 3000
        if kind == "multi":
            assert row["h"] == 237 and row["v"] == 1 and len(set(row["on"])) == 894
    assert counts == dict(sq1=1, sq3=41, sq5=88, plushess=1, multi=1, sq6=189, deg6=99)
    assert masses == dict(sq1=6109310709, sq3=394820487157, sq5=444726863642,
                          plushess=492214308, multi=167737120, sq6=8383691571,
                          deg6=25299695498)
    assert sum(masses.values()) == 880000000005
    print("PASS constants, coefficient counts and sums", u)
    logs = HERE / "logs"
    record, = [s for s in (logs / "host-enumeration.log").read_text(encoding="utf-8-sig").splitlines()
               if s.startswith("PASS captured terminal graphs full ")]
    with np.load(BytesIO(raw_arrays), allow_pickle=False) as table:
        assert [table[k].shape for k in ("g", "ix", "sl")] == [(81125,), (81125, 8), (81125,)]
        digests = [sha256(table[k].tobytes()).hexdigest() for k in ("g", "ix", "sl")]
        assert record.split()[-4:] == ["81125", *digests]
    print("PASS three saved arrays agree with the earlier enumeration log")
    checks = (logs / "rebuild.log").read_text(encoding="utf-8-sig").splitlines()
    assert checks[-1] == "PASS main"
    endpoints = [s.split() for s in checks if s.startswith("endpoint ") and "denominator bits" in s]
    assert len(endpoints) == 4
    for row, t, d, z in zip(endpoints[-2:], (u, b), ("4.9530e-10", "3.3199e-9"),
                             ("6.4661e-10", "3.9204e-9"), strict=True):
        assert F(row[1]) == t and row[2] == "diagonal" and row[5] == "polar"
        assert F(row[3]) >= F(d) > 0 and F(row[6]) >= F(z) > 0
    # Read the two adjusted, not the unadjusted, values after each endpoint.
    start, = [i for i, s in enumerate(checks)
              if s.startswith("RUN checkbound19.py certificate19.json full")]
    stop, = [i for i, s in enumerate(checks)
             if s.startswith("PASS checkbound19.py certificate19.json full")]
    run = [s.split() for s in checks[start:stop] if s.startswith(("endpoint ", "exact adjusted minima "))]
    assert len(run) == 4 and F(run[0][1]) == t0 and F(run[2][1]) == b
    for j in (1, 3):
        assert run[j][:3] == ["exact", "adjusted", "minima"]
        assert len(run[j]) == 5 and min(map(F, run[j][3:])) > 0
    assert F(run[1][3]) >= F("5.4778e-12") and F(run[1][4]) >= F("1.1193e-14")
    assert "PASS independent exact deck correction 1313370 13123 81125 mode full" in "\n".join(checks)
    print("PASS all three rows of Table 3 agree with recorded fractions")

    # Exact comparison for Theorem 1.1. No floating point arithmetic is used.
    beta = F("4.9530e-10")
    assert all(min(F(row[3]), F(row[6])) >= beta for row in endpoints[-2:])
    U = F("0.55685852447743")
    assert t0 < U < u and u - U == F("4.1855e-10")
    assert [(t - t0)*10**14 for t in (U,u)] == [49065807,49107662]
    assert beta * (U - t0) > M * (u - U) * (u - t0)
    threshold = u - beta*(u - t0)/(M*(u - t0) + beta)
    assert threshold < U
    assert U - F(5,9) == F(1172672029687,9*10**14)
    assert F("0.557073") - U == F("0.00021447552257")
    print("PASS affine interpolation and final upper bound", U)
    print("PASS strict rational margin", beta*(U-t0)/(u-t0) - M*(u-U))

    appendix = (logs / "appendix.log").read_text(encoding="utf-8-sig")
    assert "PASS links" in appendix and "PASS witness" in appendix
    print("PASS appendix log markers")


if __name__ == "__main__":
    main()
