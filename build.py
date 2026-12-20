from pathlib import Path
import sys, json, base64
from openpyxl import load_workbook
here = Path(__file__).resolve().parent
root = here
sys.path.insert(0,str(root))
from ingest import sources
files = sorted((root/'data').glob('*.pdf'))
book = next((root/'data').glob('*.xlsx'))
rows = iter(load_workbook(book,read_only=True,data_only=True)['Inventory'].values)
header = next(rows)
items = []
for i,row in enumerate(rows,2):
    record = dict(zip(header,row))
    if record['status'] != 'Proposed':
        items.append(dict(record,row=i))
data = dict(items=items, policies=[s for s in sources() if s['kind']=='text'],
            workbook=book.name,files={p.name:base64.b64encode(p.read_bytes()).decode() for p in files+[book]})
html = (here/'template.html').read_text().replace('/*DATA*/',json.dumps(data,default=str).replace('<',r'\u003c')).replace('/*SEARCH*/',(here/'search.js').read_text() + '\n' + (here/'faithfulness.js').read_text())
(here/'index.html').write_text(html)
