"""The number pattern of the CV checker, and a possible fix. Written for this video; not merged anywhere.

Run:  python fix_try.py
"""
import re

NOW = re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)*\+?(?![A-Za-z])")  # tools/cv/_cvlib.py, line 32
FIX = re.compile(r"(?<![A-Za-z\d])\d+(?:[.,]\d+)*\+?[A-Za-z]*")  # keep the letters after the digits

print(f"{'text':<18}{'now':<12}{'fix'}")
for text in ("12 pipelines", "5k users", "40ms", "120+ jobs", "B2B, S3, Python 3"):
    print(f"{text:<18}{str(NOW.findall(text)):<12}{FIX.findall(text)}")
