# SmartStock

CEN 4010 Final Project · Eduardo Boulocq  
[GitHub repository](https://github.com/eboulocq/SmartStock)

SmartStock helps grocery stockers decide when an empty shelf needs a physical inventory count. It reads a shelf note, compares the recorded quantity with the replenishment minimum (MASC), and shows the stocker what to check and why.

## Problem and stakeholder feedback

I chose this problem based on my experience stocking dairy. When a shelf is empty, the product might still be in the cooler, or the recorded count might be wrong. I spoke with a grocery replenishment specialist with 15 years of experience. They pointed to inaccurate counts on empty shelves as a major source of lost sales, especially when the count is above MASC. The system can show enough product while customers have nothing to buy from the shelf.

A low-stock report would miss the whole milk example in the demo because the system shows 12 units and the minimum is 8. An empty-shelf list would group the milk with yogurt, even though the yogurt is already below its minimum and follows routine replenishment. SmartStock uses both pieces of information to flag the milk for a count check.

## Architecture

```mermaid
flowchart LR
    A["CSV evidence"] --> B["Shelf-note classifier"]
    B --> C["Inventory policy"]
    C --> D["Stocker review"]
    D --> E["Decision CSV"]
```

SmartStock adapts the course’s **Decision Intelligence** architecture. A local classifier compares shelf notes with labeled examples. For instance, it interprets “shelf looks completely bare” as empty and sends “maybe empty” for verification. The prototype uses that classification and a fixed inventory rule to recommend an action. This design runs offline and makes each recommendation traceable to its inputs.

| Evidence | Recommendation |
| --- | --- |
| Empty shelf and recorded count at or above MASC | Physical count |
| Empty shelf and recorded count below MASC | Routine replenishment |
| Stock visible | No empty-shelf action |
| Unclear shelf note or invalid quantity | Verify data |

The stocker chooses the final action from the options shown, including referral to a lead. The review file keeps the original shelf note, interpreted shelf condition, recommendation, reason, and final action together.

## Set up and run

Install **Python 3.9 or newer**. The prototype uses the Python standard library and needs no packages, API keys, or configuration files.

From the repository, select **Code → Download ZIP**, extract it, and open a terminal in the folder containing `smartstock.py`. You can also clone the repository. On Windows, use `py` in place of `python` if needed.

```sh
python smartstock.py sample.csv
python smartstock.py sample.csv --review review.csv
python -m unittest -v
```

1. The first command previews the recommendations. Check that **whole milk** gets a physical count, **vanilla yogurt** gets routine replenishment, and **cream cheese** goes to verification.
2. In the interactive demo, enter `2` for whole milk to record **stock found**. Press Enter for the six remaining items to accept their recommendations.
3. Open `review.csv`. The whole milk row should show **physical count** as the recommendation and **stock found** as the final action. Use a fresh output filename each time you run the review command.

## Validation

I ran the sample CSV and the automated tests on Windows. **All five tests passed.** The suite checks seven sample records, including counts below, equal to, and above MASC. It also checks unclear notes, invalid quantities, missing CSV columns, invalid menu choices, and whether an existing review file is preserved.

The interactive test verifies that the app saves the stocker’s **stock found** decision while retaining the original **physical count** recommendation and the recorded quantity.

## Limits and AI assistance

The prototype uses fictional records and a small set of labeled shelf notes. It runs locally and records review decisions in a CSV. Store staff retain authority over inventory adjustments. The demo verifies the workflow on sample cases. Accuracy on real shelf notes, time savings, and impact on sales haven’t been measured. Use fictional data when trying the demo.

I used ChatGPT to draft the Python code, tests, and documentation. I ran the sample cases and test suite on Windows to verify the behavior described here. The checkpoint proposed an optional generated summary. The implemented prototype uses an example-based classifier and a fixed decision rule, so the demo can be reproduced offline.
