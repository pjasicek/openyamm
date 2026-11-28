"""Append one Meshy job row to Hesper's SPENDING.md (run under flock output/hesper_hive/locks/spending.lock).
Usage: log_spend.py <credits> <text>"""
import sys
from pathlib import Path
p = Path(__file__).resolve().parents[3] / 'projects/hesper_hive/SPENDING.md'
credits, text = int(sys.argv[1]), sys.argv[2]
lines = p.read_text().rstrip('\n').split('\n')
last = [l for l in lines if l.startswith('| 2026')][-1].split('|')
row = f"| 2026-11-25 | V-C1 | hh_hellwyrm_claude {text} | {credits} |  | {int(last[6]) + credits} | {last[7].strip()} |"
with p.open('a') as f:
    f.write(row + '\n')
print(row)
