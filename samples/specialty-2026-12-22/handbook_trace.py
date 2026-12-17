"""A real search with a trace: where does the right chunk land, and does it survive the cut?

Run inside a clone of https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi (commit 1cf954f), no API key:
    uv run python /path/to/handbook_trace.py .
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "modules" / "04-rag" / "python"))
from rag_mau import tat_ca_doan, tim  # noqa: E402  (tat_ca_doan = all chunks, tim = search)

QUESTION = "bao lâu phải hiệu chuẩn lại máy đo pH"  # how often must I recalibrate the pH meter
RIGHT = "01_hieu_chuan_ph#4"
KEEP = 3  # what the module sends to the model

for titles in (False, True):
    chunks, texts = tat_ca_doan(ngu_canh=titles)
    found = [c.id for c in tim(chunks, texts, QUESTION, k=len(chunks))]
    rank = found.index(RIGHT) + 1
    print(f"title copied into each chunk: {'yes' if titles else 'no'}")
    print(f"  candidates {len(found)}, right chunk at rank {rank}, sent to the model: {'yes' if rank <= KEEP else 'no'}")
