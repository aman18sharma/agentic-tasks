# Chinook SQLite Agent — Sample Questions

Ten test prompts for querying the Chinook SQLite database (`Chinook.db`) across single-table lookups, multi-table joins, aggregations, and retry-loop edge cases.

## 1. Basic Queries (1–2 Tables)

1. **Customer directory:** *"List the first 10 customers with their full name, country, and email address."*
2. **Track count by genre:** *"How many tracks are in each genre, sorted from highest to lowest count?"*
3. **Top billing countries:** *"Which 5 billing countries have the highest total invoice revenue?"*
4. **Long tracks filter:** *"Find all tracks longer than 5 minutes (300,000 milliseconds) along with their composer and unit price."*

## 2. Multi-Table Joins & Revenue

5. **Top artists by revenue:** *"Which 5 artists have generated the highest total sales revenue?"*
6. **Sales support agent totals:** *"Show total sales revenue for each sales support agent, including agent name and title."*
7. **Top US genres:** *"What are the top 5 most purchased genres by customers in the USA?"*
8. **Top albums by revenue:** *"List the top 5 albums by total track sales revenue, including the album title and artist name."*

## 3. Complex Aggregations & Retry Stress Tests

9. **Monthly revenue with SQLite dates:** *"Show monthly total invoice revenue for 2010 using YYYY-MM formatting."* *(Tests SQLite `STRFTIME` date formatting.)*
10. **All employees including zero sales:** *"Find total revenue per employee, including employees with zero assigned customer sales."* *(Tests `LEFT JOIN` paths across `Employee`, `Customer`, `Invoice`, and `InvoiceLine`, and exercises the retry loop if a join or column is misguessed on attempt 1.)*