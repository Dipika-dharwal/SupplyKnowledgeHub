# Supply Knowledge Hub

Open **index.html** in a browser. The page works offline and includes copies of all eight original documents. Anyone with the HTML file can download them, including the proposed rows in the workbook.

Ask about a SKU such as SQ-0001, search for a product such as blue pens, or select a category. The Policies tab opens numbered sections. The 1,000 published SKU records are a snapshot of the supplied synthetic workbook. The 500 proposed rows are excluded from search. Prices are workbook base prices and do not include quantity discounts.

Policy questions use local keyword ranking with topic hints. Fixed uses 44 words with an eight-word overlap. Hybrid groups sentences within a section, targeting 55 words. Semantic uses the PDF's own topic boundaries. A match is a passage to check against the draft policy. Search does not use a language model, remember prior questions, calculate quotes or verify live availability.

## Rebuild after updating the documents

Keep the same workbook schema, filenames and numbered PDF format in data/. Use Python 3.11 or newer.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python build.py

Edit template.html and search.js for interface and search changes. Rebuilding replaces index.html. Run node test_search.js to check the included dataset. Optional UI tests use Python Playwright with Chrome installed and run with python3 test_ui.py.

## Faithfulness score

The score above the answer is the percentage of checks that passed, rounded down. Inventory checks compare visible fields or grouped row labels to the embedded workbook snapshot. Policy checks look for exact text segments in the cited section after normalizing whitespace. Only the displayed answer is scored. Missing results show N/A. Direct extracts generally score 100% even when the retrieved passage misses the question. The score does not assess relevance, completeness or whether a source is current. The logic lives in faithfulness.js.

## Evaluation

The [evaluation matrix](EVALUATION.md) compares Fixed, Hybrid and Semantic search on the same 1,547 prompts per mode. It includes expected evidence for each policy question, actual misses and instructions for regenerating the report with [evaluate.py](evaluate.py).

On the initial snapshot (`21596c0`), all three modes found the right section for 21 of 24 policy questions. Semantic showed the required evidence in all 21 because it displays the full section. Fixed showed it in 19 and Hybrid, the default, in 18. For example, Hybrid found the shipping policy for a split shipment but omitted the supplier confirmation rule from the first passage. Expand **Read full section** when a condition appears to be missing.

The main opportunities are to distinguish inventory questions from policy questions about reserving stock, recognize paraphrases such as “send something back,” and distinguish splitting a shortage from split-shipment freight. All modes also treated a library book question as a catalog return. A perfect faithfulness score can accompany a wrong topic.

Both regression suites passed on this snapshot. Run them separately from the matrix.

| Command | Coverage |
| --- | --- |
| `node test_search.js` | Search examples, category membership, stock and missing results across all modes |
| `.venv/bin/python test_ui.py` | Chrome interactions, citations and scores, detection of an altered price, mobile overflow and PDF download |

The UI suite requires Chrome and Playwright. Install the latter with `.venv/bin/python -m pip install playwright` after the rebuild setup.
