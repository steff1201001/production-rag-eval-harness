# RAG Evaluation Report

- Generated at: 2026-12-19T23:22:51.454999+00:00
- Dataset: northbridge-banking-policy-golden-v1
- Questions: 16
- Generation model: local-extractive-v1
- Judge model: local-faithfulness-judge-v1
- Judge provider: local

## Aggregate metrics

- Retrieval precision@4: 0.6562
- Retrieval recall@4: 1.0000
- Faithfulness (LLM-as-judge / local fallback): 1.0000
- Citation accuracy (F1 vs golden citations): 0.8125
- Citation validity (cited IDs present in retrieved docs): 1.0000
- Mean latency: 0.767 ms
- p50 latency: 0.741 ms
- p95 latency: 1.028 ms
- Mean estimated cost: $0.00013638
- Total estimated cost: $0.00218205
- Mean prompt tokens: 400.94
- Mean completion tokens: 127.06

## Per-question results

### q01: What documents are required to open a personal checking account?

- Retrieved: POL-ACCT-001, POL-KYC-001, POL-RET-001
- Relevant: POL-ACCT-001, POL-KYC-001
- Citations: POL-ACCT-001, POL-KYC-001, POL-RET-001
- Expected citations: POL-ACCT-001
- Precision@4: 0.6667
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.5000
- Latency: 1.093 ms
- Estimated cost: $0.00022050
- Judge rationale: 2/2 answer sentences were supported by retrieved policy text.
- Answer: To open a personal checking account, the applicant must provide: An unexpired government-issued photo ID Social Security number or ITIN Proof of residential address dated within 90 days, such as a utility bill or lease, if the address is not printed on the photo ID An initial deposit of at least $25 for basic checking This policy describes eligibility, documentation, funding, and approval rules for opening personal checking and savings accounts at Northbridge Community Bank. Before a personal checking or savings account is opened, the bank must collect: Full legal name Date of birth Residential street address (a P.O. box alone is not sufficient) Taxpayer identification number (SSN or ITIN) An unexpired government-issued photo identification, such as a passport, state driver license, or military ID Account opening documents, including CIP evidence, are retained for five years after the account is closed. [POL-ACCT-001] [POL-KYC-001] [POL-RET-001]

### q02: When must the bank file a Currency Transaction Report for cash activity?

- Retrieved: POL-AML-001, POL-ACCT-001, POL-RET-001
- Relevant: POL-AML-001
- Citations: POL-AML-001, POL-ACCT-001, POL-RET-001
- Expected citations: POL-AML-001
- Precision@4: 0.3333
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.5000
- Latency: 0.801 ms
- Estimated cost: $0.00015420
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: A Currency Transaction Report (CTR) is filed for cash-in or cash-out transactions that exceed $10,000 in a single business day by or on behalf of the same person. Cash funding above $10,000 triggers Currency Transaction Report procedures under POL-AML-001. Currency Transaction Reports and supporting cash logs are retained for five years. Structuring is the act of breaking cash deposits or withdrawals into amounts at or below $10,000 to evade Currency Transaction Report filing. [POL-AML-001] [POL-ACCT-001] [POL-RET-001]

### q03: What is structuring and how should staff handle it?

- Retrieved: POL-AML-001, POL-PRIV-001, POL-LOAN-001
- Relevant: POL-AML-001
- Citations: POL-AML-001
- Expected citations: POL-AML-001
- Precision@4: 0.3333
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.627 ms
- Estimated cost: $0.00012495
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Structuring is the act of breaking cash deposits or withdrawals into amounts at or below $10,000 to evade Currency Transaction Report filing. Staff must not advise a customer how to avoid a CTR. Apparent structuring is escalated the same day, even if each individual transaction is below the reporting threshold. Scenarios include rapid movement of funds, activity inconsistent with the customer profile, structuring, and high-risk corridor wires. [POL-AML-001]

### q04: What is the cutoff time for domestic Fedwire outgoing wires?

- Retrieved: POL-WIRE-001, POL-FEE-001
- Relevant: POL-WIRE-001
- Citations: POL-WIRE-001, POL-FEE-001
- Expected citations: POL-WIRE-001
- Precision@4: 0.5000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.6667
- Latency: 0.683 ms
- Estimated cost: $0.00012360
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Domestic Fedwire outgoing wires submitted after 4:30 p.m. Eastern Time on a business day are processed on the next business day. International SWIFT wires submitted after 3:00 p.m. Eastern Time are processed on the next business day. The standard outgoing domestic wire fee is $25. Outgoing domestic wires cost $25. [POL-WIRE-001] [POL-FEE-001]

### q05: When is callback verification required for an outgoing wire?

- Retrieved: POL-WIRE-001
- Relevant: POL-WIRE-001
- Citations: POL-WIRE-001
- Expected citations: POL-WIRE-001
- Precision@4: 1.0000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.644 ms
- Estimated cost: $0.00012015
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: This policy governs outgoing and incoming wire transfers for retail and commercial customers of Northbridge Community Bank, including cutoff times, callback verification, sanctions screening, and recall procedures. Outgoing wires of $5,000 or more require callback verification to a phone number already on file. The standard outgoing domestic wire fee is $25. The standard outgoing international wire fee is $45. [POL-WIRE-001]

### q06: How long does the bank have to investigate an unauthorized debit card transaction?

- Retrieved: POL-CARD-001
- Relevant: POL-CARD-001
- Citations: POL-CARD-001
- Expected citations: POL-CARD-001
- Precision@4: 1.0000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.808 ms
- Estimated cost: $0.00013365
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: This policy covers debit card issuance, PIN handling, lost or stolen cards, unauthorized transaction disputes, and provisional credit for Northbridge Community Bank consumer accounts. A customer must notify the bank of an unauthorized electronic fund transfer within 60 days after the statement showing the transfer is sent. Customers must report a lost or stolen debit card immediately through the 24-hour card line or digital banking. Liability for unauthorized debit card transactions follows Regulation E. [POL-CARD-001]

### q07: What minimum FICO score and debt-to-income ratio are required for an unsecured personal loan?

- Retrieved: POL-LOAN-001
- Relevant: POL-LOAN-001
- Citations: POL-LOAN-001
- Expected citations: POL-LOAN-001
- Precision@4: 1.0000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.874 ms
- Estimated cost: $0.00013635
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Unsecured personal loans require a minimum FICO score of 660, a debt-to-income ratio at or below 40 percent, and at least 12 months of credit history. Auto loans require a minimum FICO score of 640 and a loan-to-value ratio at or below 110 percent of vehicle value. Debt-to-income is monthly debt obligations, including the proposed loan payment, divided by gross monthly income. Unsecured personal loans fund to the customer's Northbridge deposit account. [POL-LOAN-001]

### q08: Can staff send customer nonpublic personal information through personal email?

- Retrieved: POL-PRIV-001, POL-LOAN-001
- Relevant: POL-PRIV-001
- Citations: POL-PRIV-001
- Expected citations: POL-PRIV-001
- Precision@4: 0.5000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.762 ms
- Estimated cost: $0.00014550
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Staff must not send NPI through personal email or unapproved messaging apps. Nonpublic personal information (NPI) includes Social Security numbers, account numbers, balances, transaction history, loan files, and authentication data. Public information such as a name on a recorded mortgage is not NPI by itself, but combinations that identify a customer and reveal a financial relationship are treated as NPI. This policy defines how Northbridge Community Bank collects, uses, shares, and protects customer nonpublic personal information under the Gramm-Leach-Bliley Act and applicable state privacy laws. [POL-PRIV-001]

### q09: How quickly must a written customer complaint be acknowledged and resolved?

- Retrieved: POL-COMP-001, POL-RET-001
- Relevant: POL-COMP-001
- Citations: POL-COMP-001
- Expected citations: POL-COMP-001
- Precision@4: 0.5000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.744 ms
- Estimated cost: $0.00012225
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Written complaints are acknowledged within five business days. A complaint is any expression of dissatisfaction about a product, service, fee, employee, or decision, whether oral or written. Every complaint is logged in the complaint system within one business day with the customer identifier, product, channel, and a factual summary. Staff must not discourage a customer from filing a complaint. [POL-COMP-001]

### q10: When is the basic checking monthly maintenance fee waived?

- Retrieved: POL-FEE-001, POL-ACCT-001, POL-OD-001
- Relevant: POL-FEE-001, POL-ACCT-001
- Citations: POL-FEE-001, POL-ACCT-001
- Expected citations: POL-FEE-001
- Precision@4: 0.6667
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.6667
- Latency: 0.670 ms
- Estimated cost: $0.00014220
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Basic checking has a $12 monthly maintenance fee. The fee is waived when the account maintains a $500 average daily balance or receives a qualifying direct deposit of at least $250 in the statement cycle. Savings accounts have a $5 monthly fee waived when the balance is at least $300. Basic checking has no monthly fee when the customer maintains a $500 average daily balance or receives a qualifying direct deposit of at least $250. [POL-FEE-001] [POL-ACCT-001]

### q11: Do customers need to opt in before overdraft fees are charged on ATM or everyday debit card transactions?

- Retrieved: POL-OD-001, POL-FEE-001
- Relevant: POL-OD-001
- Citations: POL-OD-001, POL-FEE-001
- Expected citations: POL-OD-001
- Precision@4: 0.5000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.6667
- Latency: 1.007 ms
- Estimated cost: $0.00015060
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Regulation E requires affirmative opt-in before the bank charges an overdraft fee on ATM or everyday debit-card transactions. Checks, ACH debits, and recurring debit-card payments may be paid into overdraft at the bank's discretion. Everyday debit-card and ATM transactions are declined when funds are insufficient unless the customer has opted in to overdraft coverage for those transactions. Overdraft and NSF fees are not charged on transactions of $5 or less. [POL-OD-001] [POL-FEE-001]

### q12: How long are authentication and administrative audit logs retained?

- Retrieved: POL-RET-001, POL-SEC-001, POL-PRIV-001
- Relevant: POL-SEC-001, POL-RET-001
- Citations: POL-RET-001, POL-SEC-001
- Expected citations: POL-RET-001
- Precision@4: 0.6667
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.6667
- Latency: 0.651 ms
- Estimated cost: $0.00011025
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Authentication and administrative audit logs are retained for 18 months. Production systems emit structured audit logs for authentication, authorization failures, data exports, and administrative changes. Logs are retained for 18 months in the central logging platform and are protected from alteration. Currency Transaction Reports and supporting cash logs are retained for five years. [POL-RET-001] [POL-SEC-001]

### q13: How long must CIP records be retained after an account is closed?

- Retrieved: POL-RET-001, POL-KYC-001
- Relevant: POL-KYC-001, POL-RET-001
- Citations: POL-RET-001, POL-KYC-001
- Expected citations: POL-KYC-001
- Precision@4: 1.0000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.6667
- Latency: 0.738 ms
- Estimated cost: $0.00011670
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Account opening documents, including CIP evidence, are retained for five years after the account is closed. CIP records, including copies of identification and verification results, are retained for five years after the account is closed. Privacy notices and opt-out records are retained for five years after the customer relationship ends. Security incident records are retained for five years after closure. [POL-RET-001] [POL-KYC-001]

### q14: What encryption is required for customer NPI in transit and at rest?

- Retrieved: POL-SEC-001, POL-PRIV-001
- Relevant: POL-SEC-001
- Citations: POL-SEC-001, POL-PRIV-001
- Expected citations: POL-SEC-001
- Precision@4: 0.5000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 0.6667
- Latency: 0.727 ms
- Estimated cost: $0.00012825
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Customer NPI is encrypted in transit with TLS 1.2 or higher and at rest with AES-256. Encryption keys are stored in the bank key-management service. Public information such as a name on a recorded mortgage is not NPI by itself, but combinations that identify a customer and reveal a financial relationship are treated as NPI. The bank does not sell customer NPI. [POL-SEC-001] [POL-PRIV-001]

### q15: What happens if a wire matches a sanctions list?

- Retrieved: POL-WIRE-001
- Relevant: POL-WIRE-001
- Citations: POL-WIRE-001
- Expected citations: POL-WIRE-001
- Precision@4: 1.0000
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.603 ms
- Estimated cost: $0.00011355
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: Every outgoing and incoming wire is screened against OFAC and internal sanctions lists before release. A potential match places the wire in a hold queue. Payments Operations must not release a held wire until Sanctions Compliance clears the match. This policy governs outgoing and incoming wire transfers for retail and commercial customers of Northbridge Community Bank, including cutoff times, callback verification, sanctions screening, and recall procedures. [POL-WIRE-001]

### q16: May the existence of a Suspicious Activity Report be disclosed to the customer?

- Retrieved: POL-AML-001, POL-RET-001, POL-SEC-001
- Relevant: POL-AML-001
- Citations: POL-AML-001
- Expected citations: POL-AML-001
- Precision@4: 0.3333
- Recall@4: 1.0000
- Faithfulness: 1.0000
- Citation accuracy: 1.0000
- Latency: 0.843 ms
- Estimated cost: $0.00013935
- Judge rationale: 4/4 answer sentences were supported by retrieved policy text.
- Answer: A Suspicious Activity Report (SAR) is filed when the bank knows, suspects, or has reason to suspect that a transaction involves funds from illegal activity, is designed to evade BSA reporting, or has no apparent lawful purpose. SAR filings and the existence of a SAR must never be disclosed to the customer. This policy defines how Northbridge Community Bank monitors customer activity for money laundering, terrorist financing, and related financial crime. It covers transaction monitoring, alerts, suspicious activity reporting, and Currency Transaction Reports. [POL-AML-001]
