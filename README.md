# SmartStock

CEN 4010 final project prototype · Eduardo Boulocq

A dairy stocker sees an empty shelf, but the inventory system still shows units
on hand. SmartStock helps the stocker distinguish routine restocking from a
possible inventory discrepancy that needs a physical count.

## Set up and run

Install Python 3.9 or newer. No packages, API keys, or configuration files are
required. From the GitHub repository, use **Code → Download ZIP** or clone using
the repository URL shown under **Code**. Open a terminal in the extracted or
cloned project folder. On Windows, use `py` in place of `python` if needed.

```sh
python smartstock.py sample.csv
python smartstock.py sample.csv --review review.csv
python -m unittest -v
```

The first command previews recommendations. The second lets you accept a
recommendation with Enter or choose a numbered action. For whole milk, choose
**2** to record **stock found**. Accept the other recommendations with Enter.
Open `review.csv` to see the original evidence, recommendation, and final
decision together. Use a fresh output filename for each review.

## Architecture

```mermaid
flowchart LR
    A["CSV evidence"] --> B["Shelf-note classifier"]
    B --> C["Inventory policy"]
    C --> D["Stocker review"]
    D --> E["Decision CSV"]
```

The local classifier compares words in the shelf note to labeled fictional
examples. It can interpret a new phrase and abstains when the match is weak or
ambiguous. A deterministic policy uses that interpretation, the recorded
quantity, and the replenishment minimum. An empty shelf at or above the minimum
triggers a physical count recommendation. An empty shelf below it follows
routine replenishment. An unclear note or invalid count goes to verification.
The reviewer selects the final action. The output CSV preserves the source
values and how the system and reviewer handled them.

This adapts the course's Decision Intelligence architecture. Its GenAI
option-framing stage is implemented here as a local example-based classifier
with predefined actions. There is no generative model at runtime. The narrower
design supports offline reproduction and makes it possible to inspect errors.

## Sample data and validation

Use `sample.csv` or fictional data with the same headers. Keep confidential
inventory records, credentials, and personal information out of the repository.
The automated suite verifies seven sample cases, additional uncertain inputs and
invalid quantities, missing headers, and interactive review. It also verifies
that an existing decision file is preserved. The sample includes counts above,
below, and equal to the threshold, plus visible stock and an unfamiliar but
recognizable shelf note.

The classifier has a small fictional example set. Accuracy on real notes,
worker adoption, and time savings have yet to be measured. The prototype has
no live inventory integration, and authorized staff decide any inventory change.

## AI assistance

ChatGPT helped map the course architecture to the checkpoint design, scaffold
the CLI, draft tests, and revise the documentation. The design moved from an
optional generated summary to a small, auditable classifier. The final action
stayed with the stocker. Automated tests and a local review run provide evidence
for the behavior described here. Stakeholder interviews were not conducted as
part of this prototype run.
