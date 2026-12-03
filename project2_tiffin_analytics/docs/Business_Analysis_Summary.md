# Business Analysis & Unit Economics Summary
## TiffinBox Delivery — Conversion Funnel, Payment Reliability & Zone Margin Optimization

**Project ID:** BA-P2-2025  
**Analyst:** Nitin Kumar  
**Domain:** Hyperlocal D2C Food & Subscription Delivery (Chandigarh Tricity)  
**Dataset Scope:** 1,400 Customers | 3,586 Orders | 6,186 Web Sessions (Jul–Dec 2025)

---

### 1. Business Context & Objectives
Building on the UI/UX design & business logic planning for the Tiffin Service Website (cart flow + GPay/PhonePe/COD integration), this analysis evaluates **6 months of post-launch operational data** to identify conversion bottlenecks, payment cancellations, and zone-level profitability.

---

### 2. Key Performance Snapshot
- **Total Net Revenue:** ₹5,506,442 across **3,296 delivered orders** (Average Delivered AOV: **₹1,670.64**).
- **Gross Contribution Margin:** **₹1,847,232 (33.55%)** after food and delivery costs.
- **Overall Session-to-Order Conversion:** **53.28%** (6,186 visits → 5,415 menu views → 4,659 cart adds → 3,977 checkouts → 3,296 completed orders).
- **Overall Order Cancellation Rate:** **8.09%** (290 cancelled out of 3,586 orders).

---

### 3. Critical Business Findings
1. **Cash-on-Delivery (COD) Erosion:**
   - **COD cancellation rate is 18.28%** (193 cancelled out of 1,056 orders), compared to **3.28% for GPay** and **4.49% for PhonePe**.
   - COD generates only ₹413,069 in contribution vs. ₹765,924 from GPay and ₹668,240 from PhonePe.
2. **October PhonePe Gateway Anomaly Detected:**
   - Cohort funnel monitoring revealed PhonePe checkout completion dropped from **88.36% in September** to **76.71% in October** (recovering to **87.22% in November**), indicating a localized payment gateway timeout issue during peak October traffic.
3. **Zone Delivery Cost Asymmetry:**
   - **Chandigarh Sectors** yields a **36.74% contribution margin** (₹723,875 contribution).
   - **Zirakpur / IT Park** yields only **28.07% margin** (₹280,802 contribution) because delivery costs consume **16.7% of net revenue** (₹167,487 delivery cost on ₹1,000,461 revenue).
4. **Plan & Segment LTV Drivers:**
   - **High-Protein Fitness** is the highest-margin plan at **39.55%** (₹872,649 contribution) vs. **Standard Veg Tiffin** at **25.38%**.
   - **Fitness Enthusiasts** show an **86.04% repeat rate** and **₹6,413.99 avg LTV**, more than double **Student / PG** customers (**₹2,679.05 avg LTV**, **60.41% repeat rate**).

---

### 4. Actionable Business Recommendations
| Initiative | Target Area | Expected Impact |
| :--- | :--- | :--- |
| **1. UPI Prepay Incentive + COD Verification** | Payment Flow | Offer ₹30 instant discount or priority slot on GPay/PhonePe and add OTP confirmation for first-time COD orders to cut COD cancellations from 18.3% toward <10%. |
| **2. Automated Checkout Retry & Fallback** | Checkout UX | When a UPI intent fails (as in Oct PhonePe dip), auto-prompt instant switch to GPay/UPI ID within the modal without clearing the cart. |
| **3. Zirakpur / IT Park Minimum Order & Batching** | Logistics & Pricing | Set minimum 5-meal pack or ₹25 delivery fee for single-meal orders in Zirakpur/IT Park to lift zone margin from 28.1% toward 33%+. |
| **4. Fitness Plan Subscription Upsell** | Retention | Target Working Professionals with 15-meal *High-Protein Fitness* trial packs to expand higher-margin recurring revenue. |
