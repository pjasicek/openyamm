import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('where.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
print(sorted(set(map(str,PN))) if 'PN' in globals() else [k for k in globals() if k.isupper()])
