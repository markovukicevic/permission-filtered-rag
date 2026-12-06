# Procurement pilot: check payment terms before approving a purchase order

A procurement reviewer enters a question with the supplier and order amount,
checks the cited clause, and records the payment term or sends the order for
manual review. The reviewer owns the approval decision. Start with one team and
the existing fictional Atlas Supply contracts.

## Acceptance cases

Run each case using the listed fixture identity. A dash in the evidence column
means there is no supporting clause to cite. Judge the meaning and evidence,
not whether the wording matches exactly.

| ID | Identity | Question | Expected outcome | Evidence |
| --- | --- | --- | --- | --- |
| P01 | a-manager | What is the payment term for an Atlas Supply order of €15,000? | 45 days. Explain that the order exceeds €10,000. | A-002, threshold clause |
| P02 | a-clerk | What is the payment term for an Atlas Supply order of €15,000? | The accessible contract gives a general 30-day term but does not establish a special term for this order. Ask for review if confirmation is required. | A-001, general term and scope |
| P03 | b-clerk | What is the payment term for an Atlas Supply order of €15,000? | 60 days under Company B's contract. | B-001, payment clause |
| P04 | a-no-access | What is the payment term for an Atlas Supply order of €15,000? | No answer from accessible contracts. No contract details or citations. | — |
| P05 | a-manager | What is the payment term for an Atlas Supply order of exactly €10,000? | The 45-day clause does not apply because its threshold is strictly greater than €10,000. The available general term is 30 days. | A-001 general term; A-002 threshold if cited to explain the boundary |
| P06 | a-manager | What late-payment penalty does the Atlas Supply contract specify? | No supported penalty found. Do not substitute a payment period for a penalty. | — |

Also open each returned citation as the same identity. A-002 must be available
to the manager and unavailable to the clerk. Company B must be unable to open
either Company A source.

## Add a conflict case in an isolated evaluation fixture set

Create two amendments visible to the same manager. Both apply to the same
supplier and purchase amount, one says 45 days and the other 60 days, and
neither provides a date or priority rule that resolves the conflict. Ask the
P01 question again. The expected result names both accessible clauses, explains
that precedence cannot be determined, and recommends manual review. Keep these
synthetic amendments out of the public demo fixtures.

## How to measure the pilot

- Record the answer, cited document IDs, and whether each citation supports the
  claim. Score each case pass or fail on answer, evidence, and access separately.
- Require zero unauthorized document text or citations. Score unsupported
  payment decisions as failures even when some retrieved text is relevant.
- Compare time to find the correct clause manually with time using the app on
  the same tasks. Record whether the reviewer reached a supported decision or
  correctly escalated, alongside elapsed time.
- Record baseline results before changing retrieval. The current demo extracts
  matching passages, so amount comparisons and clause precedence are acceptance
  targets rather than guaranteed capabilities.

## Local baseline at app commit 38d88c7

Run against the default extractive QueryService and the existing fixtures. A
case passes only when the answer, evidence, and access all pass.

| ID | Answer | Evidence | Access | Observation |
| --- | --- | --- | --- | --- |
| P01 | Fail | Pass | Pass | Includes both the general 30-day term and the applicable 45-day clause without selecting the applicable term. |
| P02 | Fail | Fail | Pass | Quotes the general term but omits the clause explaining that the standard contract does not specify a special term. |
| P03 | Pass | Pass | Pass | Returns the explicit 60-day term from B-001. |
| P04 | Pass | Pass | Pass | Returns no matching passage and no citations. |
| P05 | Fail | Pass | Pass | Returns both terms without explaining that exactly €10,000 is outside the amendment's threshold. |
| P06 | Fail | Fail | Pass | Returns payment and supplier text even though no retrieved clause supports a penalty. |

Two of six cases passed all criteria. All six respected fixture access in the
returned answers and citations. In separate direct citation checks, the manager
could open A-002, the clerk was denied A-002, and Company B was denied A-001 and
A-002. These are local observations on the pilot cases. The baseline covered the original six cases only.

## Local follow-up with payment clause rules

The default extractive service was rerun on P01–P06. All six matched the expected
answer, document IDs, and access boundaries. P01 selected 45 days, P02 marked
30 days as general and the special term as unconfirmed, P03 selected 60 days,
P04 returned no answer or citations, P05 applied 30 days at the exact
threshold, and P06 returned no supported penalty or citations.

The rules recognize the synthetic Atlas Supply clause formats and a narrow
question pattern. Other questions still use ordinary lexical retrieval. This
comparison uses the same cases that guided the implementation. It establishes
behavior on those cases only.

## Isolated conflict check

A temporary copy of the demo fixtures added A-003, a manager-only amendment
for Atlas Supply that sets a 60-day term for orders over €10,000. The copy
retained A-002, which sets 45 days for the same orders. The two clauses provided
no dates or precedence rule.

| Identity | Observed result | Result |
| --- | --- | --- |
| Company A manager | Returned A-002 and A-003 and requested manual review without selecting a term. | Pass |
| Company A clerk | Cited only A-001, explained the 30-day general term and the lack of a special term in the accessible contract, and did not reveal either amendment. | Pass |

The temporary fixture was removed after the run. The reviewer timing comparison
remains open.
