import re
from functools import cache
from pypdf import PdfReader
from pathlib import Path
CORPUS = sorted((Path(__file__).resolve().parent / "data").glob("*.pdf"))


@cache
def sources():
    rows = []
    for path in CORPUS:
        url = '/data/' + path.name
        for page in PdfReader(path).pages:
            text = page.extract_text().split('Synthetic catalog')[0]
            for section in re.split(r'(?m)(?=^[A-Z]\d+ +)', text)[1:]:
                code, title, body = section.split(maxsplit=1)[0], *section.split('\n',1)
                rows.append(dict(doc_id=code, citation=path.stem.split('_')[0]+' · '+' '.join(title.split()),
                                 excerpt=' '.join(body.split()), url=url+'#page='+str(page.page_number+1),kind='text'))
    return rows
