# Business Requirements Document (BRD)
## Healthcare Patient Support SLA & Escalation Optimization

**Project ID:** BA-P1-2025  
**Analyst:** Nitin Kumar  
**Domain:** UK Telehealth & Online Pharmacy Operations (Modeled on UK Patient Support Workflows)  
**Analysis Period:** July 1, 2025 – December 31, 2025 (2,624 Support Tickets & Linked Orders)

---

### 1. Executive Summary & Problem Statement
Patient support operations experienced a **28.47% overall SLA breach rate** (71.53% compliance vs. an 85.0% operational target) and a **23.63% Tier-2 escalation rate** across 2,624 tickets in H2 2025.  
Critically, linked order data proves that SLA failures directly hurt patient retention: **30-day repeat order rate drops from 71.26% (when resolved within SLA without escalation) to 32.08% (when both SLA is breached and the ticket is escalated)**—a **39.18 percentage-point drop**.

---

### 2. Root-Cause Findings (Data-Backed)
| Dimension | Key Finding | Metric Impact |
| :--- | :--- | :--- |
| **Issue Category** | **Dosage / Clinical Query** & **Prescription Delay** account for 44.0% of volume but drive most SLA misses. | Breach rates: **61.04%** (Dosage) and **54.57%** (Prescription Delay) vs. **0.25%** (Account Verification). |
| **Support Channel** | **Email** lags severely behind **Live Chat** and **Phone**. | Email avg first response: **35.0 mins** (44.97% breach) vs. Live Chat: **4.8 mins** (16.21% breach). |
| **Shift Coverage** | **UK Evening shift (14:00–22:00)** suffers the highest SLA breach rate across both Tier 1 and Tier 2. | Evening breach: **34.61% (Tier 1) / 36.57% (Tier 2)** vs. Morning Tier 2: **19.05%**. |
| **Retention Impact** | Repeat purchase behavior degrades sharply with delayed or escalated resolutions. | 30-day repeat rate: **71.26%** (Clean SLA) vs. **48.13%** (Breached only) vs. **32.08%** (Breached + Escalated). |

---

### 3. AS-IS vs. TO-BE Process Flow
- **AS-IS:** All incoming tickets (Email, Chat, Phone) enter a generic FIFO queue; clinical/dosage queries wait in the same triage flow before reaching Tier-2/clinical staff, causing Monday/Tuesday spikes and evening backlogs.
- **TO-BE:**
  1. **Automated Priority Triage:** Auto-route *Dosage / Clinical Query* (SLA 90m) and *Prescription Delay* (SLA 120m) directly to a fast-track clinical/pharmacy queue upon creation.
  2. **Email Deflection & Macros:** Trigger instant status-lookup self-service links for *Delivery Tracking* and *Prescription Delay* emails to cut email first-response time from 35 mins to <15 mins.
  3. **Shift Rebalancing:** Shift 1 Tier-2 specialist overlap into the 16:00–21:00 UK Evening window to clear late-day prescription queues.

---

### 4. Functional Requirements (FR)
| Req ID | Requirement | Acceptance Criteria |
| :--- | :--- | :--- |
| **FR-01** | Category-based SLA routing | Tickets tagged *Dosage / Clinical Query* or *Prescription Delay* bypass Tier-1 general queue and assign priority `High`. |
| **FR-02** | SLA Breach Early-Warning Alert | Dashboard & ticketing rule flags tickets reaching **75% of `sla_target_mins`** without resolution. |
| **FR-03** | Automated Pharmacy Dispatch Sync | Live order dispatch status integrated into agent CRM screen to reduce *Prescription Delay* & *Delivery Tracking* handle time. |
| **FR-04** | Weekly Shift & CSAT Scorecard | Automated Power BI / SQL refresh tracking agent compliance, channel first-response time, and 30-day repeat order correlation. |

---

### 5. Projected Business Impact
- Reducing *Prescription Delay* and *Email* SLA breaches by 40% via fast-track triage and evening Tier-2 coverage is projected to lift overall SLA compliance from **71.53% to ~84%+** and recover **~120–150 repeat 30-day orders per half-year** (approx. **£10,300–£12,900** in retained order value at £86 avg order value).
