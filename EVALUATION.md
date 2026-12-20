# Supply Knowledge Hub evaluation matrix

The embedded snapshot matches 1000 published workbook rows, 19 extracted policy sections and 8 downloadable files.

| Measure | Fixed | Hybrid | Semantic |
| --- | --- | --- | --- |
| Indexed passages | 42 | 38 | 19 |
| Published SKU lookup | 1000/1000 (100.0%) | 1000/1000 (100.0%) | 1000/1000 (100.0%) |
| Proposed SKU exclusion | 500/500 (100.0%) | 500/500 (100.0%) | 500/500 (100.0%) |
| Inventory filters | 18/18 (100.0%) | 18/18 (100.0%) | 18/18 (100.0%) |
| Correct first section | 21/24 (87.5%) | 21/24 (87.5%) | 21/24 (87.5%) |
| Correct section with evidence | 19/24 (79.2%) | 18/24 (75.0%) | 21/24 (87.5%) |
| Passage in cited source | 22/22 (100.0%) | 22/22 (100.0%) | 22/22 (100.0%) |
| Unrelated queries rejected | 4/5 (80.0%) | 4/5 (80.0%) | 4/5 (80.0%) |

## Policy questions

Pass requires the expected section and the exact evidence below in the first visible passage. Partial means the section was correct but the evidence was missing. Other cells show the actual result.

| Target | Question | Required evidence | Fixed | Hybrid | Semantic |
| --- | --- | --- | --- | --- | --- |
| I1 | What does low stock mean? | One minimum order remains | Pass | Pass | Pass |
| I2 | Do I need consent to split a shortage? | Ask before splitting a request | S2 | S2 | S2 |
| I3 | Is a restock date guaranteed? | A recorded restock date is an estimate | Pass | Pass | Pass |
| N1 | What should I ask the supplier about a pricing conflict? | Confirm the applicable quantity thresholds and price | Pass | Pass | Pass |
| N2 | Which email should I use for a supplier inquiry? | sales@officeiq.example | Pass | Pass | Pass |
| O1 | What if I request less than the minimum order quantity? | ask before increasing the quantity | Partial | Partial | Pass |
| O2 | How do I convert pieces to packs? | round up to a whole pack | Pass | Pass | Pass |
| O3 | Does an estimate reserve inventory? | do not reserve inventory | No match | No match | No match |
| P1 | Can I combine bulk discounts? | Never pool quantities across SKUs or combine discounts | Pass | Pass | Pass |
| P2 | What are the standard discount thresholds for Computing? | Computing, Electrical, Desk 10 25 100 | Pass | Pass | Pass |
| P3 | How do pricing exceptions change thresholds? | Double all three P2 quantities | Pass | Pass | Pass |
| P4 | What should I hide for conflicting prices? | hide every price, discount and subtotal | Pass | Pass | Pass |
| R1 | What is the return window? | within 30 calendar days of delivery | Pass | Pass | Pass |
| R2 | How soon must I report damaged goods? | within five business days of delivery | Pass | Pass | Pass |
| S1 | Do weekends count toward transit time? | Weekends and holidays do not count | Pass | Pass | Pass |
| S2 | What qualifies for free shipping? | single standard domestic shipment qualifies for free shipping when the merchandise subtotal after discounts is at least $1,000 | Pass | Pass | Pass |
| A1 | Where do I start when choosing a substitute? | Start with the same product type | Pass | Pass | Pass |
| A2 | When comparing alternatives, does under $18 include $18? | “Under $18” excludes $18 | Pass | Pass | Pass |
| A3 | What if no purchase plan fits the budget? | explain the verified shortfall | Pass | Pass | Pass |
| S2 | Does a split shipment qualify for free shipping? | split shipment Request supplier confirmation | Partial | Partial | Pass |
| R2 | Does the damage policy specify refund timing? | refund timing are unspecified | Pass | Partial | Pass |
| O2 | Can I infer pack size from a photo? | Never infer a pack size from the photo | Pass | Pass | Pass |
| R1 | How many days do I have to send something back? | within 30 calendar days of delivery | No match | No match | No match |
| S1 | When does the delivery clock start? | begins after dispatch | Pass | Pass | Pass |

## Filter and unrelated-query failures

| Mode | Question | Expected | Observed |
| --- | --- | --- | --- |
| Fixed | How do I return a library book? | No match | R1 |
| Hybrid | How do I return a library book? | No match | R1 |
| Semantic | How do I return a library book? | No match | R1 |

## Scope and reproduction

Each mode receives the same questions. SKU checks require the exact published ID or explicit missing ID. Filters require all and only the expected SKUs, ignoring order. They cover each category and stock status, available Shipping supplies and blue pens by product name. Proposed rows remain in the downloadable workbook.

Passage agreement checks every returned policy passage on the policy set against its cited PDF section using the project extractor. It excludes inventory and no-match responses. Exact evidence is a minimum check and can miss equivalent wording. The questions were written from this catalog and include repeated topics. Results do not estimate accuracy on live traffic.

The unrelated prompts were “What is the weather?”, “Who is the CEO?”, “How do I reset my password?”, “How do I return a library book?”, “What is the stock market price?”.

Run `python3 evaluate.py` with Python 3.11+, requirements.txt and Node.js installed. To refresh this report after a successful run, use `python3 evaluate.py > matrix.tmp && mv matrix.tmp EVALUATION.md`. Source mismatches stop the run. Retrieval misses are reported without changing the exit code.
