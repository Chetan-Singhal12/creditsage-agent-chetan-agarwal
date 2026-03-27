# E-commerce Price Intelligence System

## Case Study: Building an AI-Powered Pricing Strategy Solution

---

## Business Context

You are working as a data scientist / AI engineer for **BookMart**, a mid-sized e-commerce company specializing in book sales. The online book market is highly competitive and price-sensitive, with customers frequently comparing prices across multiple platforms before making purchases.

BookMart's current challenges:
- **Manual price monitoring** is time-consuming and error-prone
- **Reactive pricing decisions** often come too late to capture market opportunities
- **Inventory mismanagement** leads to stockouts on popular items and excess inventory on slow movers
- **Inconsistent margins** due to lack of systematic pricing strategy

The management team has tasked you with building an **intelligent pricing system** that can automate competitive analysis, integrate with internal operations data, and generate actionable pricing recommendations.

---

## Problem Statement

> Build an AI-powered system that automates competitor price monitoring, analyzes internal inventory and sales patterns, and generates data-driven pricing recommendations to optimize both competitiveness and profitability.

---

## Objectives

1. **Competitive Price Intelligence**
   - Monitor competitor prices from external sources
   - Identify products where BookMart is overpriced or underpriced relative to competition
   - Track price positioning across the product catalog

2. **Inventory & Sales Analysis**
   - Analyze current inventory levels and identify items at risk
   - Understand sales velocity and trends for each product
   - Predict potential stockouts before they occur

3. **Actionable Pricing Strategy**
   - Generate pricing recommendations that balance competitiveness with profitability
   - Prioritize actions based on business impact
   - Maintain target profit margins while staying competitive

---

## Data Available

### 1. Product Catalog (`data/products.csv`)

Contains the company's product information:

| Column | Description |
|--------|-------------|
| `product_id` | Unique product identifier (e.g., B001, B002) |
| `title` | Book title |
| `category` | Product category (Poetry, Fiction, Nonfiction, etc.) |
| `cost_price` | Cost to BookMart (in GBP) |
| `selling_price` | Current selling price (in GBP) |
| `competitor_match` | Title used to match with competitor products |

**Sample Data:**
```
product_id,title,category,cost_price,selling_price,competitor_match
B001,A Light in the Attic,Poetry,25.50,51.77,A Light in the Attic
B002,Tipping the Velvet,Historical Fiction,40.00,53.74,Tipping the Velvet
B003,Soumission,Fiction,38.00,50.10,Soumission
...
```

---

### 2. Inventory Data (`data/inventory.csv`)

Contains current inventory status:

| Column | Description |
|--------|-------------|
| `product_id` | Product identifier |
| `title` | Book title |
| `stock_level` | Current units in stock |
| `reorder_point` | Stock level that triggers reorder |
| `warehouse_location` | Warehouse code |
| `last_restock_date` | Date of last inventory replenishment |
| `supplier` | Supplier name |
| `lead_time_days` | Days required for supplier delivery |

**Sample Data:**
```
product_id,title,stock_level,reorder_point,warehouse_location,last_restock_date,supplier,lead_time_days
B001,A Light in the Attic,45,20,WH-A1,2024-02-15,BookSupply Co,7
B002,Tipping the Velvet,12,15,WH-A2,2024-02-10,LitDistributors,5
B005,Sapiens: A Brief History,3,30,WH-B2,2024-01-15,BigBooks Inc,14
...
```

---

### 3. Sales History (`data/sales_history.csv`)

Contains recent sales transactions:

| Column | Description |
|--------|-------------|
| `date` | Transaction date |
| `product_id` | Product identifier |
| `title` | Book title |
| `units_sold` | Number of units sold |
| `unit_price` | Price per unit at time of sale |
| `revenue` | Total revenue (units_sold x unit_price) |
| `customer_segment` | Customer type (Retail, B2B) |

**Sample Data:**
```
date,product_id,title,units_sold,unit_price,revenue,customer_segment
2024-02-01,B001,A Light in the Attic,3,51.77,155.31,Retail
2024-02-01,B005,Sapiens: A Brief History,5,54.23,271.15,Retail
2024-02-01,B011,Starving Hearts,8,13.99,111.92,Retail
...
```

---

### 4. External Data Source: Competitor Prices

For competitor pricing data, you can scrape prices from [books.toscrape.com](http://books.toscrape.com) - a demo e-commerce website designed for web scraping practice.

The site contains:
- ~1000 books across various categories
- Each book has: title, price, rating (1-5 stars), availability status
- No anti-bot measures (safe for scraping)
- Legal to use for practice

---

## Key Business Rules

1. **Target Profit Margin**: 25% minimum
2. **Price Competitiveness**: Stay within 10% of competitor prices when possible
3. **Stockout Prevention**: High-velocity items should never stock out
4. **Reorder Trigger**: Stock falls below reorder point = immediate attention needed

---

## Expected Deliverables

Your solution should be able to:

1. **Gather competitive intelligence**
   - Scrape competitor prices programmatically
   - Match competitor products with BookMart's catalog
   - Calculate price differences and identify positioning

2. **Analyze internal operations**
   - Assess inventory health across all products
   - Calculate sales velocity and identify trends
   - Predict which products are at risk of stockout

3. **Generate recommendations**
   - Produce pricing recommendations with clear rationale
   - Prioritize actions by urgency and business impact
   - Balance multiple factors (competition, inventory, margins)

4. **Create actionable reports**
   - Executive summary of pricing position
   - Prioritized action items
   - Risk alerts for inventory and pricing issues

---

## Evaluation Criteria

Your solution will be evaluated on:

| Criteria | Weight | Description |
|----------|--------|-------------|
| **Technical Implementation** | 30% | Code quality, architecture, error handling |
| **Business Logic** | 25% | Correct application of pricing rules and business constraints |
| **Integration** | 20% | Effective combination of external and internal data sources |
| **Actionability** | 15% | Quality and usefulness of recommendations |
| **Documentation** | 10% | Code comments, explanation of approach |

---

## Hints & Considerations

- Think about how different components of the system need to work together
- Consider what information each analysis step needs from previous steps
- Web scraping should be done respectfully (rate limiting)
- Price comparisons need fuzzy matching since titles may not be exact matches
- Inventory decisions should factor in lead times
- Not all products may have competitor matches - handle gracefully

---

## Getting Started

1. Load and explore the provided CSV data files
2. Test connectivity to books.toscrape.com
3. Understand the data schema and relationships
4. Design your approach before coding
5. Build incrementally and test each component

---

## Submission Requirements

- Jupyter notebook with complete solution
- All code should be runnable
- Include markdown explanations of your approach
- Demonstrate end-to-end workflow
- Show sample outputs and recommendations

---

**Good luck!**

*This case study tests your ability to build intelligent systems that combine external data gathering, internal data analysis, and AI-powered decision support.*
