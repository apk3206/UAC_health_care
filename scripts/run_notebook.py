"""Run the project's plain-Python notebook cells and save fresh text/table/figure outputs."""
from pathlib import Path
import os
import sys
import base64
import contextlib
import io
import json
import traceback
import nbformat
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
path = ROOT / 'notebooks/uac_care_load_analysis.ipynb'
notebook = nbformat.read(path, as_version=4)
nbformat.validate(notebook)
namespace = {'__name__': '__main__'}
outputs = []

def display(*objects):
    for obj in objects:
        data = {'text/plain': repr(obj)}
        if hasattr(obj, '_repr_html_'):
            html = obj._repr_html_()
            if html:
                data['text/html'] = html
        outputs.append(nbformat.v4.new_output('display_data', data=data))

def show(*args, **kwargs):
    for number in plt.get_fignums():
        figure = plt.figure(number)
        buffer = io.BytesIO()
        figure.savefig(buffer, format='png', bbox_inches='tight', dpi=110)
        outputs.append(nbformat.v4.new_output('display_data', data={
            'image/png': base64.b64encode(buffer.getvalue()).decode(),
            'text/plain': f'Figure {number}',
        }))
    plt.close('all')

try:
    import IPython.display
    IPython.display.display = display
except ImportError:
    pass
namespace['display'] = display
plt.show = show
count = 0
for index, cell in enumerate(notebook.cells):
    if cell.cell_type != 'code':
        continue
    count += 1
    outputs = []
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
            exec(compile(cell.source, f'{path}:cell-{index}', 'exec'), namespace)
    except Exception:
        print(buffer.getvalue())
        traceback.print_exc()
        raise
    text = buffer.getvalue()
    if text:
        outputs.insert(0, nbformat.v4.new_output('stream', name='stdout', text=text))
    cell.outputs = outputs
    cell.execution_count = count
    print(f'Cell {index} passed ({len(outputs)} outputs)')
    if index >= len(notebook.cells) - 5:
        print(text)
nbformat.validate(notebook)
nbformat.write(notebook, path)
print(f'Executed {count} code cells; fresh outputs saved.')
