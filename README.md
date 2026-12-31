# Handbook access · Remediation tracker

**One finding remains open.** A reader in the Samba lab could still read a new edit 30 seconds after group removal. A new connection with the same account was denied. File services needs an agreed deadline for terminating access and a test of that deadline.

[Current report](STATUS.md) · [OSCAL register](poam.json) · [December 28 report](https://github.com/ethant-dev/oscal-remediation/blob/43fd4456e43e79e25eb554e2067f5b2895d6e47f/STATUS.md) · [December 31 lab evidence](https://github.com/ethant-dev/active-directory-lab/blob/d87869cd5a202330b97abd829cbd6920bfe02d72/RETEST.md)

## What changed in the review

| Item | December 28 | December 31 decision |
| --- | --- | --- |
| H-01 · Existing sessions | Open, overdue | Keep open. The connected reader retrieved changed bytes. Record an acceptable removal interval and test an approved response. |
| H-02 · Reader overwrite | Open, due soon | Close the scoped test. The attempted overwrite failed and the disposable copy was unchanged. Reassess after a permissions change. |
| H-03 · Stale references | Closed | Keep closed based on [two original integrity checks](https://github.com/ethant-dev/active-directory-lab/blob/dcd69e3/EVIDENCE.md). |

**Update for the handbook owner**

> Removing the group blocked new connections in the lab. Someone already connected could still see a new edit after 30 seconds. How soon must an existing reader lose access? Once we agree on the requirement, we can test whether our offboarding procedure meets it.

## Reproduce the report

The register links each ticket to a risk, observation and source. The team names and deadlines are fictional. The evidence comes from the Samba training environment. The file uses the [NIST OSCAL 1.2.3 release](https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3) to represent a plan of action and milestones (POA&M).

Run from this folder with Python 3.11+ in a virtual environment.

~~~sh
python -m pip install -r requirements.txt
python review.py
python -m unittest -v
~~~

On first use the script downloads the NIST JSON schema, checks its pinned checksum and caches it locally. Validation uses a Unicode-aware pattern matcher. The tracker also checks for one risk per ticket, an owner, an evidence reference and a verification note for closure.

The default report date comes from the register's UTC modification date. Use `python review.py --as-of 2027-01-07` to check aging against a later date. Earlier dates require the corresponding Git revision, so a later closure cannot appear in an earlier report. Due today through seven days ahead counts as due soon. An open item becomes overdue the day after its UTC deadline.

[Continuous integration](.github/workflows/check.yml) regenerates the dated report and rejects differences. A reviewer still needs to read the evidence and decide whether it supports the claim.

Training project developed with OpenAI Codex. No agency data, compliance certification or commercial GRC deployment is implied.
