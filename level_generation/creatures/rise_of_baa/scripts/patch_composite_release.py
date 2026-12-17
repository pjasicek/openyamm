#!/usr/bin/env python3
"""One-off edit (lane L8, 2026-12-10): the composite page frees the embedded family viewer's WebGL context before it
replaces the iframe. Switching families left every old three.js context alive until garbage collection; after five
switches headless Chrome lost a context and blocked WebGL for the page ("Web page caused context loss and was
blocked"; check_composite.mjs: the cerberus, sixth, stuck at "Loading the textured model..."). Written atomically."""
import os
from pathlib import Path

p = Path(__file__).resolve().parents[1] / 'viewer' / 'index.html'
t = p.read_text()
assert 'function releaseViewer' not in t
fn = '''// Free the shown family viewer's WebGL context before the iframe is replaced: old contexts otherwise live on until
// garbage collection, and after a few switches the browser loses one and blocks WebGL for the whole page.
function releaseViewer()
{
  const frame = $('viewer');
  if (!frame) return;
  try
  {
    for (const c of frame.contentDocument.querySelectorAll('canvas'))
    {
      const gl = c.getContext('webgl2') || c.getContext('webgl');
      const ext = gl && gl.getExtension('WEBGL_lose_context');
      if (ext) ext.loseContext();
    }
  }
  catch (e) {}
  frame.src = 'about:blank';
  frame.remove();
}

function renderFamily(f)'''
t = t.replace('function renderFamily(f)', fn, 1)
n = t.count("  $('main').innerHTML = html;")
assert n == 3, n
t = t.replace("  $('main').innerHTML = html;", "  releaseViewer();\n  $('main').innerHTML = html;")
tmp = p.with_name('.index.html.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('patched', n)
