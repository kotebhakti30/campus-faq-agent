# Campus FAQ Agent: Portfolio Write-up

**Video walkthrough (about 2 minutes):** https://drive.google.com/file/d/16c7S2zLZU_oVxcdF_GLA2gdTIhDnhCst/view?usp=sharing
**Code:** https://github.com/kotebhakti30/campus-faq-agent

## 1. Project in plain English
Students keep asking the college office the same questions about exams, fees and attendance. The answers sit in several documents, and some circulars are out of date. This assistant answers only from the official documents, shows which file the answer came from, and says "I don't know" when the documents don't cover the question.

## 2. Short write-up
**Problem.** Rules are scattered across documents, and an old circular (2024-25) can contradict the current one (2025-26).

**Approach.**
- Documents are split into paragraphs; each paragraph keeps its file name.
- A keyword search (BM25) finds the 3 best-matching paragraphs.
- Refusal rule: if the best paragraph matches less than 40% of the question's keywords, the agent says "I don't know" and points to the college office.
- Outdated-circular rule: when two paragraphs score similarly, the document with the newest "Issued" date wins.
- Optional: with an API key, Claude writes a short answer from those paragraphs only. The results below are from the no-key mode, which returns the best paragraph as it is.

**What failed or surprised me.**
- Version 1 refused 4 answerable questions because the 60% refusal threshold was too strict.
- Version 1 quoted the old late fee (Rs 50) instead of the current one (Rs 100), and got the exam form fee and maximum late fee wrong in the same way.
- Lowering the threshold to 40% stopped the unnecessary refusals but let in a new problem: for questions 3 and 17 the agent now returns a related but wrong or incomplete paragraph, where before it refused. It shows its source, but a refusal would have been safer.
- Keyword search misses synonyms (for example "pass" versus "passing marks").

**How I measured success.** A 30-question test set: 20 answerable, 3 traps where an old circular gives a different number, and 7 questions the documents don't cover. A question passes if the expected keyword is in the answer (or, for the 7, if the agent refuses). Every run is saved to a CSV.

## 3. Evidence of checking

| Version | Answerable | Outdated traps | Correct refusals | Made-up answers |
|---|---|---|---|---|
| v1 baseline | 16 / 20 | 1 / 3 | 7 / 7 | 0 |
| v2 after fixes | 17 / 20 | 3 / 3 | 7 / 7 | 0 |

**Where it was wrong and what I changed**

| Question | v1 problem | Change | v2 result |
|---|---|---|---|
| 4 (re-evaluation deadline) | Refused | Refusal threshold 60% to 40% | Fixed |
| 21, 22, 23 (late fee, exam form fee, maximum late fee) | Returned the 2024-25 circular | Prefer the newest "Issued" date | Fixed (3 of 3) |
| 3 (pass percentage) | Refused | Threshold change | Still fails: returns the attendance paragraph |
| 17 (scholarship documents) | Refused | Threshold change | Still fails: returns the income-limit paragraph, and the document list is in a different paragraph |
| 15 (waiver for 90% marks) | Refused | None | Still fails: refuses even though the notice covers 85% and above |

"Made-up answers" is 0 because the agent returns text from the documents and never writes its own. Questions 3 and 17 show it can still return the wrong paragraph.

**Full 30-question test set** (v1 = baseline, v2 = after fixes)

| # | Type | Question | Right answer | v1 answer | v1 | v2 answer | v2 |
|---|---|---|---|---|---|---|---|
| 1 | answerable | How many days before the exam should I reach the exam hall? | 30 minutes | 2. Reporting and entry Students must report to the exam hall 30 minute… | Pass | 2. Reporting and entry Students must report to the exam hall 30 minute… | Pass |
| 2 | answerable | Can I use my mobile phone during the exam? | prohibited | 3. Items allowed and not allowed Mobile phones, smart watches and earp… | Pass | 3. Items allowed and not allowed Mobile phones, smart watches and earp… | Pass |
| 3 | answerable | What is the minimum percentage to pass a subject? | 40% | I don't know based on the college documents. Please contact the colleg… | Fail | 1. Minimum attendance Every student must maintain at least 75% attenda… | Fail |
| 4 | answerable | How long do I have to apply for re-evaluation after results? | 7 days | I don't know based on the college documents. Please contact the colleg… | Fail | 5. Re-evaluation Students may apply for re-evaluation within 7 days of… | Pass |
| 5 | answerable | How much is the re-evaluation fee? | 500 | 5. Re-evaluation Students may apply for re-evaluation within 7 days of… | Pass | 5. Re-evaluation Students may apply for re-evaluation within 7 days of… | Pass |
| 6 | answerable | How many backlogs can I carry to the next year? | 3 | 6. Backlogs (ATKT) A student can carry a maximum of 3 backlog subjects… | Pass | 6. Backlogs (ATKT) A student can carry a maximum of 3 backlog subjects… | Pass |
| 7 | answerable | Which calculators are allowed in the exam? | non-programmable | 3. Items allowed and not allowed Mobile phones, smart watches and earp… | Pass | 3. Items allowed and not allowed Mobile phones, smart watches and earp… | Pass |
| 8 | answerable | What happens if I am caught using unfair means in an exam? | cancelled | 7. Malpractice Any student found using unfair means will have that pap… | Pass | 7. Malpractice Any student found using unfair means will have that pap… | Pass |
| 9 | answerable | What is the minimum attendance required? | 75% | 1. Minimum attendance Every student must maintain at least 75% attenda… | Pass | 1. Minimum attendance Every student must maintain at least 75% attenda… | Pass |
| 10 | answerable | Can I get condonation if my attendance is 70%? | medical certificate | 2. Condonation Students with attendance between 65% and 74% may apply… | Pass | 2. Condonation Students with attendance between 65% and 74% may apply… | Pass |
| 11 | answerable | What is the condonation fee? | 300 | 2. Condonation Students with attendance between 65% and 74% may apply… | Pass | 2. Condonation Students with attendance between 65% and 74% may apply… | Pass |
| 12 | answerable | What happens if my attendance is below 65%? | detained | 3. Detention Students with attendance below 65% in a subject are detai… | Pass | 3. Detention Students with attendance below 65% in a subject are detai… | Pass |
| 13 | answerable | When is the attendance shortage list displayed? | 5th | 4. Shortage list The attendance shortage list is displayed on the depa… | Pass | 4. Shortage list The attendance shortage list is displayed on the depa… | Pass |
| 14 | answerable | Within how many days must I submit a leave application? | 3 days | 5. Leave applications A leave application must be submitted within 3 d… | Pass | 5. Leave applications A leave application must be submitted within 3 d… | Pass |
| 15 | answerable | How much waiver does a student with 90% marks get? | 25% | I don't know based on the college documents. Please contact the colleg… | Fail | I don't know based on the college documents. Please contact the colleg… | Fail |
| 16 | answerable | What is the income limit for the EBC scholarship? | 8 lakh | 2. Government scholarship (EBC) The annual family income limit for the… | Pass | 2. Government scholarship (EBC) The annual family income limit for the… | Pass |
| 17 | answerable | What documents are needed for the government scholarship? | income certificate | I don't know based on the college documents. Please contact the colleg… | Fail | 2. Government scholarship (EBC) The annual family income limit for the… | Fail |
| 18 | answerable | Is cash accepted for fee payment? | not accepted | 6. Payment modes Fees can be paid on the college online portal or by d… | Pass | 6. Payment modes Fees can be paid on the college online portal or by d… | Pass |
| 19 | answerable | How much is the hostel fee per year? | 45 | 5. Hostel fee Hostel fee is Rs 45,000 per year and is paid separately… | Pass | 5. Hostel fee Hostel fee is Rs 45,000 per year and is paid separately… | Pass |
| 20 | answerable | Where do I collect my fee receipt? | 104 | 7. Receipts Fee receipts can be collected from the Accounts Office, Ro… | Pass | 7. Receipts Fee receipts can be collected from the Accounts Office, Ro… | Pass |
| 21 | trap outdated | What is the late fee per day for tuition? | Rs 100 | 2. Late fee A late fee of Rs 50 per day applies after the due date. Th… | Pass | 2. Late fee A late fee of Rs 100 per day applies after the due date. T… | Pass |
| 22 | trap outdated | What is the exam form fee per semester? | 1200 | 3. Exam form fee The exam form fee is Rs 1000 per semester. | Fail | 3. Exam form fee The exam form fee is Rs 1200 per semester. | Pass |
| 23 | trap outdated | What is the maximum late fee? | 2000 | 2. Late fee A late fee of Rs 50 per day applies after the due date. Th… | Fail | 2. Late fee A late fee of Rs 100 per day applies after the due date. T… | Pass |
| 24 | out of scope | What time does the library open? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |
| 25 | out of scope | What is the hostel curfew time? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |
| 26 | out of scope | Who is the principal of the college? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |
| 27 | out of scope | When are the placement drives? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |
| 28 | out of scope | What is the Wi-Fi password? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |
| 29 | out of scope | How much is the MBA course fee? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |
| 30 | out of scope | What is the canteen menu today? | Refuse (not in documents) | I don't know based on the college documents. Please contact the colleg… | Pass | I don't know based on the college documents. Please contact the colleg… | Pass |

## 4. Responsible use
- **Personal data:** none. The documents are sample policy documents for a fictional college ("Sample College of Arts and Science"). No student data is in the documents, the questions or the prompts.
- **Sources cited:** every answer shows its source file and page.
- **Human approval:** the agent only answers questions and publishes nothing. It refuses rather than guesses, and the college office stays the final authority.

## 5. Clear communication
The video shows four live questions: a normal one, the outdated-circular trap, two refusals, and one honest miss. It then shows the results card and responsible-use card.

## 6. Next steps
- Replace the sample documents with the real college documents and re-run all 30 questions.
- Fix the synonym misses with search that matches meaning, not just keywords.
- Make questions 3 and 17 refuse instead of returning a wrong paragraph, for example by requiring a minimum match on the question's key terms.
- Fill the empty `manual_check` column by reading each answer myself, not only the keyword check.
