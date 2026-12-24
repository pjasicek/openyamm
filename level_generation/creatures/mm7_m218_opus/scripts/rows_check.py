"""rows_check.py <before> <after>: only the rows Elf Spearman A, B, C may differ, each in eight lines."""
import re, sys
B = lambda f: re.split(r'(?m)^(?=- descriptor: )', open(f).read()); a, b = B(sys.argv[1]), B(sys.argv[2]); assert len(a) == len(b), 'number of rows'
d = [(x, y) for x, y in zip(a, b) if x != y]; n = [sum(p != q for p, q in zip(x.split('\n'), y.split('\n'))) for x, y in d]; print([x.split('\n')[0] for x, _ in d], n, 'changed lines')
assert [x.split('\n')[0] for x, _ in d] == [f'- descriptor: Elf Spearman {k}' for k in 'ABC'] and n == [8] * 3
