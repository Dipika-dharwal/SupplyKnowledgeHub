"""Evaluate the shipped offline app against its source documents and fixed prompts."""
import base64
import json
import subprocess
from pathlib import Path

from openpyxl import load_workbook
from ingest import sources

ROOT = Path(__file__).resolve().parent
MODES = ['Fixed', 'Hybrid', 'Semantic']
# Expected section, buyer question, minimum evidence in the initially shown passage.
CASES = [
    ('I1', 'What does low stock mean?', 'One minimum order remains'),
    ('I2', 'Do I need consent to split a shortage?', 'Ask before splitting a request'),
    ('I3', 'Is a restock date guaranteed?', 'A recorded restock date is an estimate'),
    ('N1', 'What should I ask the supplier about a pricing conflict?', 'Confirm the applicable quantity thresholds and price'),
    ('N2', 'Which email should I use for a supplier inquiry?', 'sales@officeiq.example'),
    ('O1', 'What if I request less than the minimum order quantity?', 'ask before increasing the quantity'),
    ('O2', 'How do I convert pieces to packs?', 'round up to a whole pack'),
    ('O3', 'Does an estimate reserve inventory?', 'do not reserve inventory'),
    ('P1', 'Can I combine bulk discounts?', 'Never pool quantities across SKUs or combine discounts'),
    ('P2', 'What are the standard discount thresholds for Computing?', 'Computing, Electrical, Desk 10 25 100'),
    ('P3', 'How do pricing exceptions change thresholds?', 'Double all three P2 quantities'),
    ('P4', 'What should I hide for conflicting prices?', 'hide every price, discount and subtotal'),
    ('R1', 'What is the return window?', 'within 30 calendar days of delivery'),
    ('R2', 'How soon must I report damaged goods?', 'within five business days of delivery'),
    ('S1', 'Do weekends count toward transit time?', 'Weekends and holidays do not count'),
    ('S2', 'What qualifies for free shipping?', 'single standard domestic shipment qualifies for free shipping when the merchandise subtotal after discounts is at least $1,000'),
    ('A1', 'Where do I start when choosing a substitute?', 'Start with the same product type'),
    ('A2', 'When comparing alternatives, does under $18 include $18?', '“Under $18” excludes $18'),
    ('A3', 'What if no purchase plan fits the budget?', 'explain the verified shortfall'),
    ('S2', 'Does a split shipment qualify for free shipping?', 'split shipment Request supplier confirmation'),
    ('R2', 'Does the damage policy specify refund timing?', 'refund timing are unspecified'),
    ('O2', 'Can I infer pack size from a photo?', 'Never infer a pack size from the photo'),
    ('R1', 'How many days do I have to send something back?', 'within 30 calendar days of delivery'),
    ('S1', 'When does the delivery clock start?', 'begins after dispatch'),
]
NEGATIVES = ['What is the weather?', 'Who is the CEO?', 'How do I reset my password?',
             'How do I return a library book?', 'What is the stock market price?']

book = next((ROOT / 'data').glob('*.xlsx'))
sheet = iter(load_workbook(book, read_only=True, data_only=True)['Inventory'].values)
header = next(sheet)
records = [dict(zip(header, row), row=i) for i, row in enumerate(sheet, 2)]
published = [r for r in records if r['status'] != 'Proposed']
sections = {p['doc_id']: p for p in sources()}
assert set(sections) == {c for c, _, _ in CASES}
for code, question, evidence in CASES:
    assert evidence in sections[code]['excerpt'], (code, evidence)

filters = {}
for category in sorted({r['category'] for r in published}):
    filters['List '+category+' products'] = [r for r in published if r['category'] == category]
for status in sorted({r['status'] for r in published}):
    filters[status+' products'] = [r for r in published if r['status'] == status]
filters['available Shipping supplies'] = [r for r in published if r['category']=='Shipping' and r['available_qty']>0]
filters['Price of blue pens?'] = [r for r in published if 'blue' in r['product'].lower() and 'pens' in r['product'].lower()]

# Execute the embedded engine so stale builds remain visible.
engine = """
const fs = require('node:fs')
const script = fs.readFileSync('index.html','utf8').split('<script>')[1].split('const $=')[0]
const {search,items,policies,files,chunks} = new Function(script+';return {search,items,policies,files,chunks}')()
const {queries,modes}=JSON.parse(fs.readFileSync(0,'utf8'))
const runs=modes.map(mode=>({
 count:policies.flatMap(p=>chunks(p.excerpt,mode)).length,
 results:queries.map(q=>{
   const {policy,rows,missing}=search(q,mode)
   return [policy?.p.doc_id,policy?.part,rows?.map(r=>r.sku)||[],missing||[]]
 })
}))
console.log(JSON.stringify({runs,items,policies,files}))
"""
queries = [r['sku'] for r in records] + list(filters) + [q for _, q, _ in CASES] + NEGATIVES
app = json.loads(subprocess.check_output(['node', '-e', engine], cwd=ROOT, text=True,
                                         input=json.dumps(dict(queries=queries, modes=MODES))))
assert app['items'] == json.loads(json.dumps(published, default=str)), 'Workbook mismatch'
assert app['policies'] == list(sections.values()), 'Policy snapshot mismatch'
assert app['files'] == {p.name: base64.b64encode(p.read_bytes()).decode()
                        for p in [book, *book.parent.glob('*.pdf')]}, 'Download mismatch'

def rate(results):
    return f'{sum(results)}/{len(results)} ({100*sum(results)/len(results):.1f}%)' if results else 'N/A'

def table(headers, rows):
    def line(values):
        return '| ' + ' | '.join(map(str, values)) + ' |'
    return '\n'.join([line(headers), line(['---']*len(headers)), *map(line, rows)])

summary = {}
details = [[c,q,e] for c,q,e in CASES]
failures = []
for mode, run in zip(MODES, app['runs']):
    results = dict(zip(queries, run['results'], strict=True))
    assert len(results) == len(queries)
    metrics = {name: [] for name in ['Published SKU lookup','Proposed SKU exclusion','Inventory filters',
                                     'Correct first section','Correct section with evidence','Passage in cited source','Unrelated queries rejected']}
    for r in records:
        sku = r['sku']
        proposed = r['status']=='Proposed'
        metrics['Proposed SKU exclusion' if proposed else 'Published SKU lookup'].append(
            results[sku] == [None,None,[],[sku]] if proposed else results[sku] == [None,None,[sku],[]])
    for q, expected in filters.items():
        code, _, rows, _ = results[q]
        wanted = [r['sku'] for r in expected]
        ok = not code and sorted(rows)==sorted(wanted)
        metrics['Inventory filters'].append(ok)
        if not ok:
            failures.append([mode,q,f'{len(wanted)} SKUs',code or f'{len(rows)} SKUs, {len(set(rows)&set(wanted))} correct'])
    for row, (target,q,evidence) in zip(details, CASES):
        code, passage, rows, _ = results[q]
        hit = code==target
        supported = hit and evidence in passage
        metrics['Correct first section'].append(hit)
        metrics['Correct section with evidence'].append(supported)
        if code:
            metrics['Passage in cited source'].append(passage in sections[code]['excerpt'])
        row.append('Pass' if supported else 'Partial' if hit else code or ('Inventory' if rows else 'No match'))
    for q in NEGATIVES:
        code, _, rows, _ = results[q]
        metrics['Unrelated queries rejected'].append(not code and not rows)
        if code or rows:
            failures.append([mode,q,'No match',code or f'{len(rows)} SKUs'])
    summary.setdefault('Indexed passages', []).append(run['count'])
    for name, values in metrics.items():
        summary.setdefault(name, []).append(rate(values))

print('# Supply Knowledge Hub evaluation matrix\n')
print(f"The embedded snapshot matches {len(published)} published workbook rows, {len(sections)} extracted policy sections and {len(app['files'])} downloadable files.\n")
print(table(['Measure',*MODES], [[label,*values] for label,values in summary.items()]))
print('\n## Policy questions\n')
print('Pass requires the expected section and the exact evidence below in the first visible passage. Partial means the section was correct but the evidence was missing. Other cells show the actual result.\n')
print(table(['Target','Question','Required evidence',*MODES],details))
print('\n## Filter and unrelated-query failures\n')
print(table(['Mode','Question','Expected','Observed'],failures) if failures else 'None.')
print('\n## Scope and reproduction\n')
print('Each mode receives the same questions. SKU checks require the exact published ID or explicit missing ID. Filters require all and only the expected SKUs, ignoring order. They cover each category and stock status, available Shipping supplies and blue pens by product name. Proposed rows remain in the downloadable workbook.\n')
print('Passage agreement checks every returned policy passage on the policy set against its cited PDF section using the project extractor. It excludes inventory and no-match responses. Exact evidence is a minimum check and can miss equivalent wording. The questions were written from this catalog and include repeated topics. Results do not estimate accuracy on live traffic.\n')
print('The unrelated prompts were ' + ', '.join(f'“{q}”' for q in NEGATIVES) + '.\n')
print('Run `python3 evaluate.py` with Python 3.11+, requirements.txt and Node.js installed. To refresh this report after a successful run, use `python3 evaluate.py > matrix.tmp && mv matrix.tmp EVALUATION.md`. Source mismatches stop the run. Retrieval misses are reported without changing the exit code.')
