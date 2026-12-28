# Handbook access · Remediation tracker

A reviewer asks whether access ends immediately when someone leaves the reader group. The lab shows that a new connection is denied. An already connected reader is a separate question. That distinction keeps the first item open.

[Management report](STATUS.md) · [OSCAL plan of action and milestones](poam.json) · [Original access review](https://github.com/ethant-dev/active-directory-lab/blob/dcd69e3/REVIEW.md)

## Decision for the weekly review

| Item | Decision | Evidence needed |
| --- | --- | --- |
| H-01 | Escalate the overdue session test to file services. | Compare a connected reader with a fresh login after removal. Have the owner document an acceptable delay. |
| H-02 | Keep the read-only claim under review. | Record the result of a write attempt on a disposable copy and compare the file before and after. |
| H-03 | Close the stale-reference issue within the lab. | [Two post-test checks](https://github.com/ethant-dev/active-directory-lab/blob/dcd69e3/EVIDENCE.md) reported zero errors. The repeat test also confirmed cleanup. |

**For the handbook owner**  
In both tests, a new connection could no longer read the handbook after group removal. We still need to find out what happens when a colleague has the handbook open. Until that test is complete, please avoid promising immediate removal.

## How the report is built

The register links a tracking item to a risk, an observation and its source. Team names, deadlines and the review calendar are fictional. Technical observations are from the Samba lab. The project uses NIST’s [OSCAL 1.2.3 release](https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3) to represent a plan of action and milestones (POA&M).

Run with Python 3.11+ in a virtual environment.

~~~sh
python -m pip install -r requirements.txt
python review.py --as-of 2026-12-28
python -m unittest -v
~~~

On first use the script downloads the NIST JSON schema, verifies its pinned checksum and caches it locally. Validation uses a Unicode-aware pattern matcher. The tracker then applies its own rules for this small register, including one risk per ticket, an owner, an evidence reference and a verification note for closure.

An open item is overdue after its UTC due date. Due today through seven days ahead counts as due soon. Overdue items are included in the open count. Changing the review date recalculates aging against the same snapshot. It does not reconstruct past status changes.

[Continuous integration](.github/workflows/check.yml) regenerates the report and rejects drift. A valid document can still contain weak evidence. A reviewer must read the source and decide whether it supports closure.

Training project developed with OpenAI Codex. No agency data, compliance certification or commercial GRC deployment is implied.
