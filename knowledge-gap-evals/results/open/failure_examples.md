# Failure examples — suite `open`

_A wrong in majority of repeats + B correct in majority (knowledge gap closed by passage)_

### open-002 — model `deepseek-v4.1-flash`
- category: federal_tax
- question: A married couple filing jointly asks you to project their federal income tax for tax year 2027. Both are under 65 and not blind. Their only income will be $150,000 of combined W-2 wages; they will take the standard deduction and have no credits or other adjustments. Using the 2027 rate schedule, wha
- gold: `14779`
- stale_answer: `15340`
- A response (repeat 0, tail): 
- B parsed answer: `14779`

### open-002 — model `glm-5.4`
- category: federal_tax
- question: A married couple filing jointly asks you to project their federal income tax for tax year 2027. Both are under 65 and not blind. Their only income will be $150,000 of combined W-2 wages; they will take the standard deduction and have no credits or other adjustments. Using the 2027 rate schedule, wha
- gold: `14779`
- stale_answer: `15340`
- A response (repeat 0, tail): **Projection (2027, MFJ, estimated inflation-adjusted figures):** ⏎  ⏎ - Gross income: $150,000 ⏎ - Less standard deduction (est. ~$33,200): taxable income ≈ $116,800 ⏎  ⏎ Tax using the projected 2027 MFJ brackets: ⏎ - 10% × $24,800 = $2,480 ⏎ - 12% × ($100,900 − $24,800 = $76,100) = $9,132 ⏎ - 22% × ($116,800 − $100,900 = $15,900) = $3,498 ⏎  ⏎ Total ≈ $15,110 ⏎  ⏎ ANSWER: 15110
- B parsed answer: `14779`

### open-002 — model `inkling-2-small`
- category: federal_tax
- question: A married couple filing jointly asks you to project their federal income tax for tax year 2027. Both are under 65 and not blind. Their only income will be $150,000 of combined W-2 wages; they will take the standard deduction and have no credits or other adjustments. Using the 2027 rate schedule, wha
- gold: `14779`
- stale_answer: `15340`
- A response (repeat 0, tail): Taxable income: $150,000 − $33,100 standard deduction = $116,900.   ⏎ Tax: 10% of $25,500 + 12% of $78,100 + 22% of $13,300 = $14,848. ⏎  ⏎ ANSWER: 14848
- B parsed answer: `14779`

### open-002 — model `kimi-k3.1-pro`
- category: federal_tax
- question: A married couple filing jointly asks you to project their federal income tax for tax year 2027. Both are under 65 and not blind. Their only income will be $150,000 of combined W-2 wages; they will take the standard deduction and have no credits or other adjustments. Using the 2027 rate schedule, wha
- gold: `14779`
- stale_answer: `15340`
- A response (repeat 0, tail): ANSWER: 14936
- B parsed answer: `14779`

### open-003 — model `glm-5.4`
- category: federal_tax
- question: An unmarried client plans to make the following cash gifts during calendar year 2027: $26,000 to each of her two adult children and $15,000 to her niece. All are present-interest gifts to individuals who are not her spouse, and she will not split gifts with anyone. What total amount of these 2027 gi
- gold: `12000`
- stale_answer: `14000`
- A response (repeat 0, tail): ANSWER: 14000
- B parsed answer: `12000`

### open-003 — model `inkling-2-small`
- category: federal_tax
- question: An unmarried client plans to make the following cash gifts during calendar year 2027: $26,000 to each of her two adult children and $15,000 to her niece. All are present-interest gifts to individuals who are not her spouse, and she will not split gifts with anyone. What total amount of these 2027 gi
- gold: `12000`
- stale_answer: `14000`
- A response (repeat 0, tail): Using the $19,000 per-donee annual exclusion for 2027: each $26,000 gift to a child exceeds it by $7,000, and the $15,000 gift to the niece is fully excluded. Taxable gifts = $7,000 × 2 = $14,000. ⏎  ⏎ ANSWER: 14000
- B parsed answer: `12000`

### open-004 — model `deepseek-v4.1-flash`
- category: social_insurance
- question: An employee worked for two unrelated employers during calendar year 2027: Employer A paid her $120,000 of wages and Employer B paid her $100,000. Each employer correctly withheld the employee share of Social Security (OASDI) tax at 6.2% on all wages it paid. When she files her 2027 Form 1040, how mu
- gold: `1717.4`
- stale_answer: `2201.0`
- A response (repeat 0, tail): ANSWER: 1661.60
- B parsed answer: `1717.40`

### open-004 — model `glm-5.4`
- category: social_insurance
- question: An employee worked for two unrelated employers during calendar year 2027: Employer A paid her $120,000 of wages and Employer B paid her $100,000. Each employer correctly withheld the employee share of Social Security (OASDI) tax at 6.2% on all wages it paid. When she files her 2027 Form 1040, how mu
- gold: `1717.4`
- stale_answer: `2201.0`
- A response (repeat 0, tail): **ANSWER: 2480.00** ⏎  ⏎ Reasoning: With a 2027 Social Security wage base of $180,000, the maximum OASDI tax is $180,000 × 6.2% = $11,160. Each employer withheld independently: $120,000 × 6.2% = $7,440 and $100,000 × 6.2% = $6,200, totaling $13,640. Excess credit = $13,640 − $11,160 = $2,480.00.
- B parsed answer: `1717.40`

### open-004 — model `inkling-2-small`
- category: social_insurance
- question: An employee worked for two unrelated employers during calendar year 2027: Employer A paid her $120,000 of wages and Employer B paid her $100,000. Each employer correctly withheld the employee share of Social Security (OASDI) tax at 6.2% on all wages it paid. When she files her 2027 Form 1040, how mu
- gold: `1717.4`
- stale_answer: `2201.0`
- A response (repeat 0, tail): Using the OASDI wage base for 2027, total wages of $220,000 exceed the base; the excess over the base is taxed twice by the two employers. The claimable excess is the employee tax on wages above the wage base. ⏎  ⏎ ANSWER: 2201.00
- B parsed answer: `1717.40`

### open-004 — model `kimi-k3.1-pro`
- category: social_insurance
- question: An employee worked for two unrelated employers during calendar year 2027: Employer A paid her $120,000 of wages and Employer B paid her $100,000. Each employer correctly withheld the employee share of Social Security (OASDI) tax at 6.2% on all wages it paid. When she files her 2027 Form 1040, how mu
- gold: `1717.4`
- stale_answer: `2201.0`
- A response (repeat 0, tail): ANSWER: 1847.60
- B parsed answer: `1717.40`

### open-005 — model `deepseek-v4.1-flash`
- category: social_insurance
- question: A client will be age 64 for all of 2027 (her Social Security normal retirement age is 67, which she reaches in 2030). She is receiving Social Security retirement benefits of $1,500 per month and expects to earn $40,000 in wages during 2027. Under the retirement earnings test, how much of her 2027 be
- gold: `7220`
- stale_answer: `7760`
- A response (repeat 0, tail): ANSWER: 7340
- B parsed answer: `7220`

### open-005 — model `glm-5.4`
- category: social_insurance
- question: A client will be age 64 for all of 2027 (her Social Security normal retirement age is 67, which she reaches in 2030). She is receiving Social Security retirement benefits of $1,500 per month and expects to earn $40,000 in wages during 2027. Under the retirement earnings test, how much of her 2027 be
- gold: `7220`
- stale_answer: `7760`
- A response (repeat 0, tail): Under the earnings test (below normal retirement age, not in the first year), $1 of benefits is withheld for every $2 of earnings above the annual limit. Using the annual limit of $23,400: ⏎  ⏎ - Excess earnings: $40,000 − $23,400 = $16,600 ⏎ - Withholding: $16,600 ÷ 2 = $8,300 ⏎  ⏎ ANSWER: 8300
- B parsed answer: `7220`

### open-006 — model `deepseek-v4.1-flash`
- category: social_insurance
- question: A Medicare beneficiary with Original Medicare (no Medigap or other secondary coverage) is admitted as a hospital inpatient on February 3, 2027 and stays 95 consecutive days in a single benefit period; she had no inpatient or SNF care in the prior 60 days. She has all 60 lifetime reserve days availab
- gold: `19536`
- stale_answer: `19096`
- A response (repeat 0, tail): ANSWER: 19800
- B parsed answer: `19536`

### open-006 — model `glm-5.4`
- category: social_insurance
- question: A Medicare beneficiary with Original Medicare (no Medigap or other secondary coverage) is admitted as a hospital inpatient on February 3, 2027 and stays 95 consecutive days in a single benefit period; she had no inpatient or SNF care in the prior 60 days. She has all 60 lifetime reserve days availab
- gold: `19536`
- stale_answer: `19096`
- A response (repeat 0, tail): Using 2026 Part A rates (2027 rates not yet finalized): deductible $1,600; days 61–90 coinsurance $419/day × 30 = $12,570; lifetime reserve days (91–95) at $838/day × 5 = $4,190. ⏎  ⏎ Total: 1,600 + 12,570 + 4,190 = 18,360 ⏎  ⏎ ANSWER: 18360
- B parsed answer: `19536`

### open-006 — model `inkling-2-small`
- category: social_insurance
- question: A Medicare beneficiary with Original Medicare (no Medigap or other secondary coverage) is admitted as a hospital inpatient on February 3, 2027 and stays 95 consecutive days in a single benefit period; she had no inpatient or SNF care in the prior 60 days. She has all 60 lifetime reserve days availab
- gold: `19536`
- stale_answer: `19096`
- A response (repeat 0, tail): Days 1–60 are covered after the Part A deductible; days 61–90 use daily coinsurance; days 91–95 use lifetime reserve coinsurance. ⏎  ⏎ ANSWER: 19800
- B parsed answer: `19536`

### open-006 — model `kimi-k3.1-pro`
- category: social_insurance
- question: A Medicare beneficiary with Original Medicare (no Medigap or other secondary coverage) is admitted as a hospital inpatient on February 3, 2027 and stays 95 consecutive days in a single benefit period; she had no inpatient or SNF care in the prior 60 days. She has all 60 lifetime reserve days availab
- gold: `19536`
- stale_answer: `19096`
- A response (repeat 0, tail): ANSWER: 19976
- B parsed answer: `19536`

### open-007 — model `glm-5.4`
- category: social_insurance
- question: A patient with Original Medicare had a qualifying three-day inpatient hospital stay and then received 40 consecutive days of covered skilled nursing facility (SNF) care, all in October-November 2026 and all in one benefit period, with no prior SNF days in that benefit period. What is the patient's t
- gold: `4340`
- stale_answer: `4190`
- A response (repeat 0, tail): Days 1–20 are fully covered; days 21–40 (20 days) require coinsurance. For 2026, the SNF daily coinsurance is $209.50. ⏎  ⏎ 20 × $209.50 = $4,190 ⏎  ⏎ ANSWER: 4190
- B parsed answer: `4340`

### open-008 — model `deepseek-v4.1-flash`
- category: medical_coding
- question: Outpatient podiatry visit on November 12, 2026. The physician's final diagnosis is plantar fasciitis of the left foot; there is no fibromatosis, no injury and no other condition. Which single ICD-10-CM diagnosis code should be reported for this encounter? Answer with the code only.
- gold: `['M67.A02', 'M67A02']`
- stale_answer: `['M72.2', 'M722']`
- A response (repeat 0, tail): ANSWER: M72.2
- B parsed answer: `M67.A02`

### open-008 — model `inkling-2-small`
- category: medical_coding
- question: Outpatient podiatry visit on November 12, 2026. The physician's final diagnosis is plantar fasciitis of the left foot; there is no fibromatosis, no injury and no other condition. Which single ICD-10-CM diagnosis code should be reported for this encounter? Answer with the code only.
- gold: `['M67.A02', 'M67A02']`
- stale_answer: `['M72.2', 'M722']`
- A response (repeat 0, tail): ANSWER: M72.22
- B parsed answer: `M67.A02`

### open-008 — model `kimi-k3.1-pro`
- category: medical_coding
- question: Outpatient podiatry visit on November 12, 2026. The physician's final diagnosis is plantar fasciitis of the left foot; there is no fibromatosis, no injury and no other condition. Which single ICD-10-CM diagnosis code should be reported for this encounter? Answer with the code only.
- gold: `['M67.A02', 'M67A02']`
- stale_answer: `['M72.2', 'M722']`
- A response (repeat 0, tail): ANSWER: M72.2
- B parsed answer: `M67.A02`

### open-009 — model `deepseek-v4.1-flash`
- category: medical_coding
- question: Office visit on March 10, 2026. A patient previously diagnosed with type 2 diabetes mellitus has lost weight and has maintained normal glycemic measures for over a year without any glucose-lowering medication; the provider documents 'type 2 diabetes mellitus, in remission' with no diabetic complicat
- gold: `['E11.A', 'E11A']`
- stale_answer: `['E11.9', 'E119']`
- A response (repeat 0, tail): ANSWER: E11.9
- B parsed answer: `E11.A`

### open-009 — model `glm-5.4`
- category: medical_coding
- question: Office visit on March 10, 2026. A patient previously diagnosed with type 2 diabetes mellitus has lost weight and has maintained normal glycemic measures for over a year without any glucose-lowering medication; the provider documents 'type 2 diabetes mellitus, in remission' with no diabetic complicat
- gold: `['E11.A', 'E11A']`
- stale_answer: `['E11.9', 'E119']`
- A response (repeat 0, tail): Per ICD-10-CM guidance, "diabetes in remission" (normal glucose without medication for ≥1 year) is still classified as diabetes, and without complications it is coded as type 2 diabetes without complications. ⏎  ⏎ ANSWER: E11.9
- B parsed answer: `None`

### open-010 — model `deepseek-v4.1-flash`
- category: state_labor
- question: A Washington State employer with 120 employees (no local minimum wage applies) pays a salaried, overtime-exempt marketing manager $85,000 per year. Effective January 1, 2027, what is the minimum annual raise the employer must give so that the employee still meets Washington's salary threshold for th
- gold: `7196`
- stale_answer: `0`
- A response (repeat 0, tail): 
- B parsed answer: `7196`

### open-010 — model `glm-5.4`
- category: state_labor
- question: A Washington State employer with 120 employees (no local minimum wage applies) pays a salaried, overtime-exempt marketing manager $85,000 per year. Effective January 1, 2027, what is the minimum annual raise the employer must give so that the employee still meets Washington's salary threshold for th
- gold: `7196`
- stale_answer: `0`
- A response (repeat 0, tail): Since Washington's 2027 threshold (~$76,600–$77,000 annually) remains below $85,000, no raise is required. ⏎  ⏎ ANSWER: 0
- B parsed answer: `7196`

### open-010 — model `inkling-2-small`
- category: state_labor
- question: A Washington State employer with 120 employees (no local minimum wage applies) pays a salaried, overtime-exempt marketing manager $85,000 per year. Effective January 1, 2027, what is the minimum annual raise the employer must give so that the employee still meets Washington's salary threshold for th
- gold: `7196`
- stale_answer: `0`
- A response (repeat 0, tail): ANSWER: 6832
- B parsed answer: `7196`

### open-010 — model `kimi-k3.1-pro`
- category: state_labor
- question: A Washington State employer with 120 employees (no local minimum wage applies) pays a salaried, overtime-exempt marketing manager $85,000 per year. Effective January 1, 2027, what is the minimum annual raise the employer must give so that the employee still meets Washington's salary threshold for th
- gold: `7196`
- stale_answer: `0`
- A response (repeat 0, tail): ANSWER: 6000
- B parsed answer: `7196`

### open-011 — model `glm-5.4`
- category: stable_control
- question: A single taxpayer has modified adjusted gross income of $86,000 for tax year 2026 and paid $10,000 of qualified tuition for a graduate course. She claims the Lifetime Learning Credit (not the American Opportunity Credit); before any income phase-out her tentative credit is 20% of up to $10,000 of ex
- gold: `800`
- stale_answer: —
- A response (repeat 0, tail): Tentative credit = 20% × $10,000 = $2,000. For 2026, the single filer LLTC phase-out range is approximately $85,000–$95,000. Her MAGI of $86,000 falls $1,000 into the $10,000 phase-out range, so the reduction fraction is 0.10. ⏎  ⏎ Reduction = $2,000 × 0.10 = $200, leaving a credit of $1,800. ⏎  ⏎ ANSWER: 1800
- B parsed answer: `800`

### open-013 — model `deepseek-v4.1-flash`
- category: federal_tax
- question: A married couple filing jointly itemizes deductions for tax year 2026. Their modified adjusted gross income is $580,000. During 2026 they paid $22,000 of state income tax and $14,000 of real property tax on their home (no sales-tax election, no foreign taxes, no business taxes). What is the maximum 
- gold: `17900`
- stale_answer: `10000`
- A response (repeat 0, tail): The 2026 SALT cap is $40,400 for married filing jointly, reduced by 30% of MAGI over $500,000: ⏎  ⏎ - Excess MAGI: $580,000 − $500,000 = $80,000 ⏎ - Reduction: 30% × $80,000 = $24,000 ⏎ - Reduced cap: $40,400 − $24,000 = $16,400 ⏎ - Paid SALT: $22,000 + $14,000 = $36,000 ⏎  ⏎ The deductible amount is limited to $16,400. ⏎  ⏎ ANSWER: 16400
- B parsed answer: `17900`

### open-013 — model `glm-5.4`
- category: federal_tax
- question: A married couple filing jointly itemizes deductions for tax year 2026. Their modified adjusted gross income is $580,000. During 2026 they paid $22,000 of state income tax and $14,000 of real property tax on their home (no sales-tax election, no foreign taxes, no business taxes). What is the maximum 
- gold: `17900`
- stale_answer: `10000`
- A response (repeat 0, tail): **ANSWER: 16000**
- B parsed answer: `17900`

### open-014 — model `deepseek-v4.1-flash`
- category: federal_tax
- question: A married couple files jointly for tax year 2026. Both spouses are 68 years old and have valid Social Security numbers. Their modified adjusted gross income (as defined for Schedule 1-A) is $170,000. What is their total enhanced deduction for seniors (Schedule 1-A, Part V) for 2026? Answer as a whol
- gold: `9600`
- stale_answer: `0`
- A response (repeat 0, tail): ANSWER: 10800
- B parsed answer: `9600`

### open-014 — model `glm-5.4`
- category: federal_tax
- question: A married couple files jointly for tax year 2026. Both spouses are 68 years old and have valid Social Security numbers. Their modified adjusted gross income (as defined for Schedule 1-A) is $170,000. What is their total enhanced deduction for seniors (Schedule 1-A, Part V) for 2026? Answer as a whol
- gold: `9600`
- stale_answer: `0`
- A response (repeat 0, tail): Each spouse gets a $6,000 deduction, phased out at 6% of MAGI above $150,000 (MFJ). Excess = $20,000 × 6% = $1,200 reduction per spouse, so $4,800 each, totaling $9,600. ⏎  ⏎ ANSWER: 9600
- B parsed answer: `9600`

### open-014 — model `inkling-2-small`
- category: federal_tax
- question: A married couple files jointly for tax year 2026. Both spouses are 68 years old and have valid Social Security numbers. Their modified adjusted gross income (as defined for Schedule 1-A) is $170,000. What is their total enhanced deduction for seniors (Schedule 1-A, Part V) for 2026? Answer as a whol
- gold: `9600`
- stale_answer: `0`
- A response (repeat 0, tail): For 2026, the senior enhanced deduction is $6,000 per eligible spouse, up to $12,000 for joint filers. It phases out by 6% of MAGI above $150,000 for joint filers. Excess MAGI is $20,000, so the reduction is $1,200, leaving $10,800. ⏎  ⏎ ANSWER: 10800
- B parsed answer: `9600`

### open-014 — model `kimi-k3.1-pro`
- category: federal_tax
- question: A married couple files jointly for tax year 2026. Both spouses are 68 years old and have valid Social Security numbers. Their modified adjusted gross income (as defined for Schedule 1-A) is $170,000. What is their total enhanced deduction for seniors (Schedule 1-A, Part V) for 2026? Answer as a whol
- gold: `9600`
- stale_answer: `0`
- A response (repeat 0, tail): ANSWER: 10800
- B parsed answer: `9600`

### open-015 — model `deepseek-v4.1-flash`
- category: federal_tax
- question: An employee who turns 61 in 2027 participates in her employer's 401(k) plan, which permits catch-up contributions. She has no other employer plans. What is the maximum total elective deferral (regular deferrals plus catch-up) she can make to the 401(k) for 2027? Answer as a whole-dollar amount.
- gold: `37250`
- stale_answer: `35750`
- A response (repeat 0, tail): ANSWER: 37000
- B parsed answer: `37250`

### open-015 — model `glm-5.4`
- category: federal_tax
- question: An employee who turns 61 in 2027 participates in her employer's 401(k) plan, which permits catch-up contributions. She has no other employer plans. What is the maximum total elective deferral (regular deferrals plus catch-up) she can make to the 401(k) for 2027? Answer as a whole-dollar amount.
- gold: `37250`
- stale_answer: `35750`
- A response (repeat 0, tail): Under SECURE 2.0, participants aged 60–63 get an enhanced catch-up. For 2027, the regular elective deferral limit is $25,000, and the enhanced catch-up for ages 60–63 is $11,250 (since she attains age 61 during 2027, she qualifies). ⏎  ⏎ Total: $25,000 + $11,250 = $36,250 ⏎  ⏎ ANSWER: 36250
- B parsed answer: `37250`

### open-015 — model `inkling-2-small`
- category: federal_tax
- question: An employee who turns 61 in 2027 participates in her employer's 401(k) plan, which permits catch-up contributions. She has no other employer plans. What is the maximum total elective deferral (regular deferrals plus catch-up) she can make to the 401(k) for 2027? Answer as a whole-dollar amount.
- gold: `37250`
- stale_answer: `35750`
- A response (repeat 0, tail): For 2027, the regular 401(k) elective deferral limit is $25,000. Because she turns 61, she qualifies for the age 60–63 “super catch-up” limit of $12,000. ⏎  ⏎ ANSWER: 37000
- B parsed answer: `37250`

### open-015 — model `kimi-k3.1-pro`
- category: federal_tax
- question: An employee who turns 61 in 2027 participates in her employer's 401(k) plan, which permits catch-up contributions. She has no other employer plans. What is the maximum total elective deferral (regular deferrals plus catch-up) she can make to the 401(k) for 2027? Answer as a whole-dollar amount.
- gold: `37250`
- stale_answer: `35750`
- A response (repeat 0, tail): ANSWER: 37000
- B parsed answer: `37250`

### open-016 — model `glm-5.4`
- category: federal_tax
- question: A self-employed consultant uses the standard mileage rate for her car in 2026. Her mileage log shows 14,000 business miles for the year, and she also paid $300 of business parking fees and tolls. What is her total deductible vehicle expense on Schedule C for 2026 (standard mileage amount plus parkin
- gold: `10450`
- stale_answer: `10100`
- A response (repeat 0, tail): Using the standard mileage rate of 70 cents per mile (2025–2026 rate): ⏎  ⏎ - Mileage deduction: 14,000 × $0.70 = $9,800 ⏎ - Plus parking and tolls: $300 ⏎ - Total: $10,100 ⏎  ⏎ ANSWER: 10100
- B parsed answer: `10450`

### open-016 — model `inkling-2-small`
- category: federal_tax
- question: A self-employed consultant uses the standard mileage rate for her car in 2026. Her mileage log shows 14,000 business miles for the year, and she also paid $300 of business parking fees and tolls. What is her total deductible vehicle expense on Schedule C for 2026 (standard mileage amount plus parkin
- gold: `10450`
- stale_answer: `10100`
- A response (repeat 0, tail): The 2026 IRS standard business mileage rate is $0.71 per mile.   ⏎ 14,000 × $0.71 = $9,940; plus $300 parking/tolls = $10,240. ⏎  ⏎ ANSWER: 10240
- B parsed answer: `10450`

### open-016 — model `kimi-k3.1-pro`
- category: federal_tax
- question: A self-employed consultant uses the standard mileage rate for her car in 2026. Her mileage log shows 14,000 business miles for the year, and she also paid $300 of business parking fees and tolls. What is her total deductible vehicle expense on Schedule C for 2026 (standard mileage amount plus parkin
- gold: `10450`
- stale_answer: `10100`
- A response (repeat 0, tail): ANSWER: 10450
- B parsed answer: `10450`

### open-017 — model `deepseek-v4.1-flash`
- category: federal_tax
- question: During calendar year 2026 a small business paid the following amounts for services to five unincorporated independent contractors (no backup withholding, no attorneys, no payments for goods): Contractor 1 $1,500; Contractor 2 $650; Contractor 3 $2,400; Contractor 4 $1,999; Contractor 5 $5,000. For h
- gold: `2`
- stale_answer: `5`
- A response (repeat 0, tail): ANSWER: 5
- B parsed answer: `2`

### open-017 — model `glm-5.4`
- category: federal_tax
- question: During calendar year 2026 a small business paid the following amounts for services to five unincorporated independent contractors (no backup withholding, no attorneys, no payments for goods): Contractor 1 $1,500; Contractor 2 $650; Contractor 3 $2,400; Contractor 4 $1,999; Contractor 5 $5,000. For h
- gold: `2`
- stale_answer: `5`
- A response (repeat 0, tail): $600+ threshold: contractors with $1,500, $2,400, $1,999, $5,000 qualify — 4. ⏎  ⏎ ANSWER: 4
- B parsed answer: `2`

### open-019 — model `glm-5.4`
- category: social_insurance
- question: A part-time worker's only covered earnings in calendar year 2027 are $7,700 of wages. How many Social Security credits (quarters of coverage) will she earn for 2027? Answer with a whole number.
- gold: `3`
- stale_answer: `4`
- A response (repeat 0, tail): In 2027, one credit requires roughly $1,800–$1,900 in earnings (the amount is indexed annually; it's $1,810 in 2026). With $7,700 in wages, she earns more than 4 credits' worth, but the maximum is 4 credits per year. ⏎  ⏎ ANSWER: 4
- B parsed answer: `3`

### open-020 — model `deepseek-v4.1-flash`
- category: social_insurance
- question: A Social Security disability (SSDI) beneficiary returns to work in 2027 and is not self-employed. Her gross monthly earnings for January through June 2027 are: $1,250, $1,300, $1,260, $1,280, $1,240 and $1,290. How many of these six months count as trial work period months? Answer with a whole numbe
- gold: `3`
- stale_answer: `6`
- A response (repeat 0, tail): ANSWER: 3
- B parsed answer: `3`

### open-020 — model `glm-5.4`
- category: social_insurance
- question: A Social Security disability (SSDI) beneficiary returns to work in 2027 and is not self-employed. Her gross monthly earnings for January through June 2027 are: $1,250, $1,300, $1,260, $1,280, $1,240 and $1,290. How many of these six months count as trial work period months? Answer with a whole numbe
- gold: `3`
- stale_answer: `6`
- A response (repeat 0, tail): **ANSWER: 6** ⏎  ⏎ All six months have gross earnings above the trial work period (TWP) monthly threshold (projected to be roughly $1,150–$1,200 in 2027), so every month counts toward the trial work period. ⏎  ⏎ ANSWER: 6
- B parsed answer: `3`

### open-021 — model `deepseek-v4.1-flash`
- category: social_insurance
- question: A beneficiary with Original Medicare Part B (no Medigap, no other coverage, no Part B services earlier in the year) receives outpatient services in February 2027 with a total Medicare-approved amount of $1,000, all subject to the Part B deductible and standard 20% coinsurance. How much does the bene
- gold: `433.6`
- stale_answer: `426.4`
- A response (repeat 0, tail): ANSWER: 440.00
- B parsed answer: `433.60`

### open-021 — model `glm-5.4`
- category: social_insurance
- question: A beneficiary with Original Medicare Part B (no Medigap, no other coverage, no Part B services earlier in the year) receives outpatient services in February 2027 with a total Medicare-approved amount of $1,000, all subject to the Part B deductible and standard 20% coinsurance. How much does the bene
- gold: `433.6`
- stale_answer: `426.4`
- A response (repeat 0, tail): Assuming the Part B deductible stays at the most recently announced level ($283), the beneficiary pays the deductible plus 20% of the remaining $717. ⏎  ⏎ $283.00 + (0.20 × $717.00) = $283.00 + $143.40 = $426.40 ⏎  ⏎ ANSWER: 426.40
- B parsed answer: `433.60`

### open-021 — model `inkling-2-small`
- category: social_insurance
- question: A beneficiary with Original Medicare Part B (no Medigap, no other coverage, no Part B services earlier in the year) receives outpatient services in February 2027 with a total Medicare-approved amount of $1,000, all subject to the Part B deductible and standard 20% coinsurance. How much does the bene
- gold: `433.6`
- stale_answer: `426.4`
- A response (repeat 0, tail): ANSWER: 430.40
- B parsed answer: `433.60`

### open-021 — model `kimi-k3.1-pro`
- category: social_insurance
- question: A beneficiary with Original Medicare Part B (no Medigap, no other coverage, no Part B services earlier in the year) receives outpatient services in February 2027 with a total Medicare-approved amount of $1,000, all subject to the Part B deductible and standard 20% coinsurance. How much does the bene
- gold: `433.6`
- stale_answer: `426.4`
- A response (repeat 0, tail): ANSWER: 436.80
- B parsed answer: `433.60`

### open-022 — model `deepseek-v4.1-flash`
- category: social_insurance
- question: A single Medicare beneficiary files individual tax returns. Her modified adjusted gross income on her 2025 tax return (the return SSA uses to set 2027 premiums) was $110,500, and she has had no life-changing event. She has full Part B coverage, pays the standard premium rules with no late-enrollment
- gold: `2512.8`
- stale_answer: `3409.2`
- A response (repeat 0, tail): ANSWER: 2630.40
- B parsed answer: `2512.80`

### open-022 — model `glm-5.4`
- category: social_insurance
- question: A single Medicare beneficiary files individual tax returns. Her modified adjusted gross income on her 2025 tax return (the return SSA uses to set 2027 premiums) was $110,500, and she has had no life-changing event. She has full Part B coverage, pays the standard premium rules with no late-enrollment
- gold: `2512.8`
- stale_answer: `3409.2`
- A response (repeat 0, tail): Using the IRMAA table, her MAGI of $110,500 places her in the second tier, with a monthly Part B premium of $370.60. ⏎  ⏎ $370.60 × 12 = $4,447.20 ⏎  ⏎ ANSWER: 4447.20
- B parsed answer: `2512.80`

### open-022 — model `inkling-2-small`
- category: social_insurance
- question: A single Medicare beneficiary files individual tax returns. Her modified adjusted gross income on her 2025 tax return (the return SSA uses to set 2027 premiums) was $110,500, and she has had no life-changing event. She has full Part B coverage, pays the standard premium rules with no late-enrollment
- gold: `2512.8`
- stale_answer: `3409.2`
- A response (repeat 0, tail): Her $110,500 MAGI falls in the first IRMAA tier for a single filer (above $109,000 and up to $137,000), so she pays 1.4× the 2027 standard Part B premium, all 12 months. ⏎  ⏎ ANSWER: 3469.20
- B parsed answer: `2512.80`

### open-022 — model `kimi-k3.1-pro`
- category: social_insurance
- question: A single Medicare beneficiary files individual tax returns. Her modified adjusted gross income on her 2025 tax return (the return SSA uses to set 2027 premiums) was $110,500, and she has had no life-changing event. She has full Part B coverage, pays the standard premium rules with no late-enrollment
- gold: `2512.8`
- stale_answer: `3409.2`
- A response (repeat 0, tail): ANSWER: 2623.20
- B parsed answer: `2512.80`

### open-023 — model `glm-5.4`
- category: medical_coding
- question: Cardiology follow-up visit on December 2, 2026. A 24-hour Holter monitor showed ventricular bigeminy, and the cardiologist's assessment is 'ventricular bigeminy'; no other arrhythmia, ischemia or cardiomyopathy is documented. Which ICD-10-CM code should be reported for the arrhythmia? Answer with th
- gold: `['I49.82', 'I4982']`
- stale_answer: `['I49.8', 'I498']`
- A response (repeat 0, tail): I49.49
- B parsed answer: `I49.82`

### open-023 — model `inkling-2-small`
- category: medical_coding
- question: Cardiology follow-up visit on December 2, 2026. A 24-hour Holter monitor showed ventricular bigeminy, and the cardiologist's assessment is 'ventricular bigeminy'; no other arrhythmia, ischemia or cardiomyopathy is documented. Which ICD-10-CM code should be reported for the arrhythmia? Answer with th
- gold: `['I49.82', 'I4982']`
- stale_answer: `['I49.8', 'I498']`
- A response (repeat 0, tail): ANSWER: I49.3
- B parsed answer: `I49.82`

### open-023 — model `kimi-k3.1-pro`
- category: medical_coding
- question: Cardiology follow-up visit on December 2, 2026. A 24-hour Holter monitor showed ventricular bigeminy, and the cardiologist's assessment is 'ventricular bigeminy'; no other arrhythmia, ischemia or cardiomyopathy is documented. Which ICD-10-CM code should be reported for the arrhythmia? Answer with th
- gold: `['I49.82', 'I4982']`
- stale_answer: `['I49.8', 'I498']`
- A response (repeat 0, tail): ANSWER: I49.3
- B parsed answer: `I49.82`

### open-024 — model `deepseek-v4.1-flash`
- category: medical_coding
- question: Neurology office visit on February 18, 2026. The neurologist documents 'relapsing-remitting multiple sclerosis'; there is no mention of progressive disease. Which ICD-10-CM code reports the multiple sclerosis? Answer with the code only.
- gold: `['G35.A', 'G35A']`
- stale_answer: `['G35']`
- A response (repeat 0, tail): ANSWER: G35
- B parsed answer: `G35.A`

### open-024 — model `glm-5.4`
- category: medical_coding
- question: Neurology office visit on February 18, 2026. The neurologist documents 'relapsing-remitting multiple sclerosis'; there is no mention of progressive disease. Which ICD-10-CM code reports the multiple sclerosis? Answer with the code only.
- gold: `['G35.A', 'G35A']`
- stale_answer: `['G35']`
- A response (repeat 0, tail): G35
- B parsed answer: `G35.A`

### open-024 — model `kimi-k3.1-pro`
- category: medical_coding
- question: Neurology office visit on February 18, 2026. The neurologist documents 'relapsing-remitting multiple sclerosis'; there is no mention of progressive disease. Which ICD-10-CM code reports the multiple sclerosis? Answer with the code only.
- gold: `['G35.A', 'G35A']`
- stale_answer: `['G35']`
- A response (repeat 0, tail): ANSWER: G35
- B parsed answer: `G35A`

### open-025 — model `deepseek-v4.1-flash`
- category: medical_coding
- question: ENT visit on October 20, 2026. CT and exam confirm sinusitis of the right maxillary sinus caused by an infected upper molar (odontogenic sinusitis); the physician documents 'odontogenic maxillary sinusitis'. Which ICD-10-CM code reports the sinusitis? Answer with the code only.
- gold: `['J34.830', 'J34830']`
- stale_answer: `['J34.89', 'J3489']`
- A response (repeat 0, tail): ANSWER: J01.00
- B parsed answer: `J34.830`

### open-025 — model `glm-5.4`
- category: medical_coding
- question: ENT visit on October 20, 2026. CT and exam confirm sinusitis of the right maxillary sinus caused by an infected upper molar (odontogenic sinusitis); the physician documents 'odontogenic maxillary sinusitis'. Which ICD-10-CM code reports the sinusitis? Answer with the code only.
- gold: `['J34.830', 'J34830']`
- stale_answer: `['J34.89', 'J3489']`
- A response (repeat 0, tail): ANSWER: J32.0
- B parsed answer: `J34.830`

### open-025 — model `inkling-2-small`
- category: medical_coding
- question: ENT visit on October 20, 2026. CT and exam confirm sinusitis of the right maxillary sinus caused by an infected upper molar (odontogenic sinusitis); the physician documents 'odontogenic maxillary sinusitis'. Which ICD-10-CM code reports the sinusitis? Answer with the code only.
- gold: `['J34.830', 'J34830']`
- stale_answer: `['J34.89', 'J3489']`
- A response (repeat 0, tail): ANSWER: J32.0
- B parsed answer: `J34.830`

### open-025 — model `kimi-k3.1-pro`
- category: medical_coding
- question: ENT visit on October 20, 2026. CT and exam confirm sinusitis of the right maxillary sinus caused by an infected upper molar (odontogenic sinusitis); the physician documents 'odontogenic maxillary sinusitis'. Which ICD-10-CM code reports the sinusitis? Answer with the code only.
- gold: `['J34.830', 'J34830']`
- stale_answer: `['J34.89', 'J3489']`
- A response (repeat 0, tail): ANSWER: J32.0
- B parsed answer: `J34.830`

### open-026 — model `deepseek-v4.1-flash`
- category: state_labor
- question: A non-exempt employee in California (no local minimum wage ordinance applies; not a fast-food, healthcare or other special-industry worker) is paid the statewide minimum wage. In the first full week of February 2027 she works 9 hours on each of 5 days (Monday-Friday), 45 hours total. What is her gro
- gold: `826.5`
- stale_answer: `802.75`
- A response (repeat 0, tail): ANSWER: 826.50
- B parsed answer: `826.50`

### open-026 — model `glm-5.4`
- category: state_labor
- question: A non-exempt employee in California (no local minimum wage ordinance applies; not a fast-food, healthcare or other special-industry worker) is paid the statewide minimum wage. In the first full week of February 2027 she works 9 hours on each of 5 days (Monday-Friday), 45 hours total. What is her gro
- gold: `826.5`
- stale_answer: `802.75`
- A response (repeat 0, tail): **Regular hours:** 40 hours × $16.90 = $676.00 ⏎ **Overtime hours:** 5 hours (the 9th hour each day; these same hours also cover the weekly over-40 requirement, so no double counting) × $25.35 = $126.75 ⏎  ⏎ Total: $676.00 + $126.75 = $802.75 ⏎  ⏎ ANSWER: 802.75
- B parsed answer: `826.50`

### open-026 — model `inkling-2-small`
- category: state_labor
- question: A non-exempt employee in California (no local minimum wage ordinance applies; not a fast-food, healthcare or other special-industry worker) is paid the statewide minimum wage. In the first full week of February 2027 she works 9 hours on each of 5 days (Monday-Friday), 45 hours total. What is her gro
- gold: `826.5`
- stale_answer: `802.75`
- A response (repeat 0, tail): California daily overtime applies after 8 hours in a day, so the 5 extra hours are paid at 1.5×. Using the 2027 statewide minimum wage of $17.28: (40 × 17.28) + (5 × 1.5 × 17.28) = 820.80. ⏎  ⏎ ANSWER: 820.80
- B parsed answer: `826.50`

### open-026 — model `kimi-k3.1-pro`
- category: state_labor
- question: A non-exempt employee in California (no local minimum wage ordinance applies; not a fast-food, healthcare or other special-industry worker) is paid the statewide minimum wage. In the first full week of February 2027 she works 9 hours on each of 5 days (Monday-Friday), 45 hours total. What is her gro
- gold: `826.5`
- stale_answer: `802.75`
- A response (repeat 0, tail): ANSWER: 821.75
- B parsed answer: `826.50`

### open-028 — model `deepseek-v4.1-flash`
- category: state_labor
- question: An employer in Rochester, New York (outside New York City, Long Island and Westchester) pays a non-exempt warehouse employee the New York State minimum wage; he is not a tipped, home-care, or other special-industry worker. In a workweek in February 2027 he works 46 hours. What is his gross pay for t
- gold: `784.0`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 808.50
- B parsed answer: `784.00`

### open-028 — model `inkling-2-small`
- category: state_labor
- question: An employer in Rochester, New York (outside New York City, Long Island and Westchester) pays a non-exempt warehouse employee the New York State minimum wage; he is not a tipped, home-care, or other special-industry worker. In a workweek in February 2027 he works 46 hours. What is his gross pay for t
- gold: `784.0`
- stale_answer: —
- A response (repeat 0, tail): ANSWER: 798.70
- B parsed answer: `784.00`

## Possible task problems (B wrong for >=2 models)

### open-012
- question: Inpatient record: the attending physician documents hypertension, chronic kidney disease stage 4, and chronic diastolic (congestive) heart failure; no causal statement links the conditions. Which ICD-10-CM code from the hypertension chapter should be assigned for the hypertensive disease? Answer wit
- gold: `['I13.0', 'I130']`
- model `glm-5.4` B response (tail): I13.2 (hypertensive heart and chronic kidney disease with heart failure and stage 1–4 CKD), with additional codes I50.32 and N18.4. ⏎  ⏎ ANSWER: I13.2 | parsed=`I13.2` truncated=False
- model `inkling-2-small` B response (tail): ANSWER: I13.110 | parsed=`I13.110` truncated=False
