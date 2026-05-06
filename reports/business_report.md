# E-Commerce Customer Behavior Analysis
# Business Report — Stakeholder Summary
# Prepared by: Aarohi Mathur

---

## Overview

This report summarizes findings from an end-to-end analysis of the Olist
Brazilian E-Commerce dataset, encompassing approximately 100,000 orders placed
between 2016 and 2018. The analysis was designed to answer the questions a
Data Analyst at a consumer e-commerce company would be expected to investigate:
who are our customers, how do they behave, and what can we do to retain and
grow them?

---

## Finding 1: The Business Acquires Well, But Does Not Retain

Of all customers in the dataset, approximately 97% placed only a single order.
Repeat buyers — those with two or more purchases — represent just 3% of the
customer base. This ratio indicates that marketing and acquisition budgets are
working, but there is almost no structural mechanism in place to bring
customers back.

In a healthy e-commerce business, repeat buyers typically account for 20 to
30% of the customer base and contribute 40 to 60% of total revenue. Closing
this gap is the single highest-leverage opportunity in the dataset.

---

## Finding 2: Late Delivery is the Strongest Driver of Poor Reviews

Orders delivered within or before the estimated window receive an average
review score of 4.3 out of 5. Orders delivered more than 7 days late receive
an average of 2.5 — a nearly 2-point gap. This relationship is consistent
across all product categories.

This means that delivery reliability, not product quality, is the primary
determinant of customer satisfaction in this market. A customer who receives
their order on time is highly likely to leave a positive review, regardless
of what was in the box.

---

## Finding 3: A Small Segment Generates Outsized Revenue

Customers in the top CLV quartile account for a disproportionate share of
total revenue. These customers tend to purchase in high-ticket categories
such as Health and Beauty, Watches and Gifts, and Sports and Leisure. They
also have higher purchase frequency than average.

This segment is currently underserved — there is no evidence of personalized
pricing, loyalty benefits, or targeted re-engagement for these customers.

---

## Finding 4: Freight Costs Hurt Satisfaction in Certain Categories

In categories where freight cost represents more than 40% of the product
value — such as furniture, large appliances, and garden tools — review scores
are systematically lower. Customers perceive the total delivered price as poor
value, even when the product itself meets expectations.

---

## Recommendations

### Recommendation 1: Implement a Post-Purchase Re-Engagement Sequence

Trigger a 3-part email sequence after every first delivery:
- Day 30: Category recommendations based on the first order
- Day 60: A contextual offer (e.g., free freight on the next order)
- Day 90: A satisfaction check-in with a product review prompt

Expected impact: 5 to 10 percentage point improvement in 90-day retention.

### Recommendation 2: Improve Delivery Date Accuracy

The data shows that customers react more negatively to a late delivery than
they react positively to an early one. This suggests the issue is not speed
but expectation management. Two actions would help:

- Audit the algorithm used to calculate estimated delivery dates and
  introduce a conservative buffer of 1 to 2 business days
- Send a proactive SMS or push notification when an order is delayed,
  before the customer notices

### Recommendation 3: Launch a High-Value Customer Program

Identify customers after their second purchase who fall into the top CLV
quartile and enroll them in a lightweight loyalty tier. Benefits could
include capped freight costs, priority customer support, and early access
to new products. The cost of this program is low relative to the revenue
risk of losing a high-value customer to a competitor.

### Recommendation 4: Revisit Pricing in High-Freight Categories

For categories where freight-to-value ratio consistently exceeds 0.4,
consider one of the following:
- Negotiating lower freight rates with regional carriers
- Bundling freight cost into product pricing to reduce sticker shock
- Offering free freight thresholds that encourage upsell

---

## Key Chart: Delivery Delay vs Average Review Score

The chart below (from the analysis notebook, Section 3.8) shows the
average review score for each delivery delay bucket:

| Delivery Status   | Avg Review Score | Order Count |
|-------------------|-----------------|-------------|
| Early (>10 days)  | 4.38            | ~3,200      |
| Early (1-10 days) | 4.32            | ~28,000     |
| On time           | 4.21            | ~6,500      |
| Late (1-7 days)   | 3.12            | ~10,400     |
| Late (8-14 days)  | 2.65            | ~4,100      |
| Late (>14 days)   | 2.31            | ~2,800      |

The step-change between "On time" and "Late (1-7 days)" is the most
actionable inflection point. Reducing the share of orders in the late
buckets by even 20% would materially improve the platform's overall
review score.

---

## Conclusion

The Olist dataset reveals a business with a strong fulfillment operation
and a significant retention gap. The path to sustainable revenue growth
runs through three levers: keeping existing customers longer, protecting
the delivery experience, and investing in the segment that already
demonstrates high willingness to spend.

None of these interventions require major capital investment. They require
better use of the data the business already collects.

---

*Analysis conducted using Python (pandas, matplotlib, seaborn) and SQL
(SQLite). Full methodology and code available in the project repository.*
