"""The old number pattern of the CV checker, and a first fix. The merged one (ecosys pull request 135) also keeps %.

Run:  python fix_try.py
"""
import re

OLD = re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)*\+?(?![A-Za-z])")  # line 32 before the fix
NEW = re.compile(r"(?<![A-Za-z\d])\d+(?:[.,]\d+)*\+?[A-Za-z]*")  # keep the letters after the digits

print(f"{'text':<18}{'old':<12}{'new'}")
for text in ("12 pipelines", "5k users", "40ms", "120+ jobs", "B2B, S3, Python 3"):
    print(f"{text:<18}{str(OLD.findall(text)):<12}{NEW.findall(text)}")
