"""Replace the text between '# >>> <name>' and '# <<< <name>' (markers included) in each target file with a block file;
with --header, only the comment header (from the start marker up to the block's first '- descriptor:' line).
Usage: replace_block.py [--header] <name> <block file> <target> [...]"""
import sys

args = sys.argv[1:]
header = args[0] == '--header'
if header:
    args = args[1:]
name, block = args[0], open(args[1]).read().strip('\n')
start, end = f'# >>> {name}', f'# <<< {name}'
for target in args[2:]:
    text = open(target).read()
    assert text.count(start) == 1 and text.count(end) == 1, target
    i = text.index(start)
    j = text.index('\n- descriptor:', i) + 1 if header else text.index(end) + len(end)
    open(target, 'w').write(text[:i] + block + ('\n' if header else '') + text[j:])
    print('REPLACED', 'header of' if header else '', name, 'in', target)
