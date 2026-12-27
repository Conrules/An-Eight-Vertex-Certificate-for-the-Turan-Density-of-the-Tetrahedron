# An Eight-Vertex Certificate for the Turán Density of the Tetrahedron

Chengshuo Qiao, Zhijun Lu and Qirui Ying

[Read the paper](Tetrahedron.pdf) · [LaTeX source](Tetrahedron.tex) · [Download the complete verification package](https://github.com/Conrules/An-Eight-Vertex-Certificate-for-the-Turan-Density-of-the-Tetrahedron/releases/download/v1.0/Tetrahedron-with-certificates.zip)

## Download for verification

Download **[Tetrahedron-with-certificates.zip](https://github.com/Conrules/An-Eight-Vertex-Certificate-for-the-Turan-Density-of-the-Tetrahedron/releases/download/v1.0/Tetrahedron-with-certificates.zip)** from [Release v1.0](https://github.com/Conrules/An-Eight-Vertex-Certificate-for-the-Turan-Density-of-the-Tetrahedron/releases/tag/v1.0) and extract it once. Run the commands below from the extracted directory. Leave the three ZIP files in `certificates/` intact.

The complete package includes the large main certificate, `certificates/Erdos500_upper19.zip`. A Git clone or GitHub’s **Code → Download ZIP** contains the paper, sources, scripts, logs and two smaller archives. To use an existing checkout, copy the main certificate from the complete package into `certificates/`.

The SHA-256 digest of the complete package is `b9d77246fe30d4c4b289e52294a0cec4f5c366a8d5c0e6f55a1c9405e4431e2d`.

## Paper

Open `Tetrahedron.pdf`. Theorem 1.1 gives the computer-assisted upper bound
π(K₄⁽³⁾) ≤ 55685852447743/100000000000000 = 0.55685852447743.
The conjectured density is 5/9. Appendix A treats two separate questions about ordered three-color constructions. Its extra assumptions are used only in the appendix.

The five LaTeX files compile independently of the certificate data. Use pdfLaTeX with the packages in the preamble of `Tetrahedron.tex`. Run from this directory.

~~~sh
pdflatex -no-shell-escape -halt-on-error Tetrahedron.tex
pdflatex -no-shell-escape -halt-on-error Tetrahedron.tex
pdflatex -no-shell-escape -halt-on-error Tetrahedron.tex
~~~

## From the recorded endpoints to Theorem 1.1

The three nested ZIP files in the complete package are unchanged. Their internal notes and logs refer to earlier intermediate bounds. The original main verifier reports U₀ = 0.55685852489598. The proof uses the remaining positive margins to obtain a smaller upper bound U. The calculations below use exact rational arithmetic.

1. In `logs/rebuild.log`, use the full list of 81,125 records. At t₀ = 0.55685803381936 take the two values on the first `exact adjusted minima` line of the full run of `checkbound19.py`. Both are positive. They already include the subtraction involving δW₇.
2. At U₀ and B, the two endpoint lines of the full run of `review19.py` give lower bounds of at least β = 4.9530 × 10⁻¹⁰. The label `polar` denotes the class II comparison.
3. The minimum over the two families of affine functions is concave. With M = 1.182347555311 from the six-vertex weights, the proof gives
   π ≤ U₀ − β(U₀ − t₀)/(M(U₀ − t₀) + β) < 0.55685852447743.
   The final rounding is upwards. The script `check_data.py` checks the recorded rational values against Table 3 and verifies the strict inequality. The original certificate vectors and their normalizations have not changed.

## Verification

Keep the ZIP files in `certificates` intact. The small consistency check and the full verification serve different purposes. The former reads the data and recorded runs. A full run regenerates the host list and evaluates the inequalities. The scripts verify the archive digests before processing the data. The complete package and the Git checkout each have their own `SHA256SUMS` for the files distributed with them.

Use a 64-bit Python installation (3.11 or later) with assertions enabled. The supplied runs used CPython 3.12.14 and the packages in `requirements.txt`. Leave PYTHONOPTIMIZE and VERIFY16_STOP_UNIX unset. The programs work offline once the dependencies have been installed. The full enumeration needs a writable working directory, enough memory and temporary storage, and can take several hours. No optimization software is required.

| Command | Purpose |
| --- | --- |
| `python -B -X utf8 check_data.py` | Check archive digests, coefficient totals, the six-vertex weight bounds, the saved arrays against the enumeration log, Tables 2 and 3, and the last interpolation. |
| `python -B -X utf8 reproduce.py replay` | Evaluate the main inequalities on both stored lists. |
| `python -B -X utf8 reproduce.py rebuild` | Also reconstruct the 80,947 records from saved positions, recompute the endpoint data and exchange estimates, and use the separately stored list of 81,125 records. |
| `python -B -X utf8 reproduce.py complete` | Run the full two-card enumeration, compare the masks, card indices and slacks with the stored arrays, and run the rebuild and main checks. |
| `python -B -X utf8 reproduce.py appendix` | Check the five-root link, both polynomial expansions, the coefficient signs and the common completions. |
| `python -B -X utf8 reproduce.py all` | Run the complete main verification and the appendix checks. |

After a new full run, compare the rational endpoint lines with Table 3. Run `check_data.py` to verify the final arithmetic using the distributed logs. The program `reproduce.py` leaves those logs unchanged.

## Files used in the proof

- Sections 2 and 3 use the inner directory containing `cert_spread.json` in `Erdos500_upper19.zip`. The command `enumerate18.py full --compare` enumerates the two highest cards. Its coverage is required for Theorem 1.1.
- Sections 4 and 5 use `certificate19.json` in the same archive. Its SHA-256 digest is `f8de1facf4918864158a1382623e3fa1927dae6a6b273338c0884f04b328a001`.
- Appendix A uses the 22,185 patterns in `in5.json` from `Erdos500_cross19.zip`. Its SHA-256 digest is `6ba494552522d677394314e586c272c482336bb39dae2d076c6b262076f50ac2`. This link is distinct from the 894-key link in Section 4. `Erdos500_flags19.zip` includes a separate check of the common-neighbor table, which also has a direct proof in the paper.
- The original run records are `logs/rebuild.log`, `logs/appendix.log` and `logs/host-enumeration.log`. The last of these is a separate full enumeration. Its final line gives the three array digests used to identify the data in the rebuild.
