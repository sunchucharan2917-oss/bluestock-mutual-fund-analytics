\# Bluestock Mutual Fund Analytics

\## Day 2 â€“ Data Cleaning and SQL Database Design



\*\*Date:\*\* 21 December 2026



\### 1. Project Objective



The objective of Day 2 was to clean the ten supplied mutual fund datasets, design a relational SQLite database, load the cleaned data and perform analytical SQL queries.



\### 2. Data Cleaning



All ten original datasets were cleaned and stored separately in the `data/processed` folder.



Total source records: \*\*87,533\*\*



| Dataset | Records |

|---|---:|

| Fund Master | 40 |

| NAV History | 46,000 |

| AUM by Fund House | 90 |

| Monthly SIP Inflows | 48 |

| Category Inflows | 144 |

| Industry Folio Count | 21 |

| Scheme Performance | 40 |

| Investor Transactions | 32,778 |

| Portfolio Holdings | 322 |

| Benchmark Indices | 8,050 |



Original raw datasets were preserved.



\### 3. SQLite Database Design



Created a SQLite database:



`data/db/bluestock\_mf.db`



Designed 11 application tables:



1\. dim\_fund

2\. dim\_date

3\. fact\_nav

4\. fact\_transactions

5\. fact\_performance

6\. fact\_aum

7\. fact\_sip\_inflows

8\. fact\_category\_inflows

9\. fact\_industry\_folio\_count

10\. fact\_portfolio\_holdings

11\. fact\_benchmark\_indices



The database includes primary keys, foreign keys and indexes.



\### 4. Database Loading and Validation



Used Python, Pandas and SQLAlchemy to load the cleaned datasets.



Results:

\- All ten datasets loaded successfully.

\- Total source records loaded: 87,533.

\- Database row counts matched the cleaned CSV files.

\- Foreign key validation errors: 0.

\- Date dimension records: 1,306.



\### 5. Analytical SQL Queries



Created and executed ten analytical SQL queries:



1\. Top five funds by AUM.

2\. Average NAV per month for each fund.

3\. SIP year-on-year growth.

4\. Transactions by state.

5\. Funds with expense ratio below 1%.

6\. Top ten funds by three-year returns.

7\. Latest AUM by fund house.

8\. Category-wise total net inflows.

9\. Portfolio sector exposure.

10\. Benchmark daily return summary.



\*\*Execution result: 10 out of 10 queries passed.\*\*



Query outputs were exported to CSV files in `reports/sql\_query\_results`.



\### 6. Data Dictionary



Generated a data dictionary directly from the SQLite database.



\- Database tables documented: 11.

\- Total columns documented: 86.

\- Includes column names, data types, primary keys, foreign keys and descriptions.



File: `docs/data\_dictionary.csv`



\### 7. Data Quality Observations



\- Twelve SIP year-on-year growth values were retained as missing because comparison data was unavailable.

\- Unusually high Sharpe ratios in three liquid funds were flagged for further review.

\- Proposed NAV scheme-code mappings remain subject to Project Manager approval.

\- Investor-level transaction information is retained locally and excluded from public GitHub.



\### 8. Deliverables



\- Ten cleaned CSV datasets.

\- SQLite database schema.

\- SQLite database loading script.

\- SQLite database.

\- Ten analytical SQL queries.

\- SQL query execution script.

\- Ten query result CSV files and execution summary.

\- Data dictionary.

\- Final cleaning audit report.



\### 9. Conclusion



Day 2 data cleaning and SQL database development activities were completed. All ten cleaned datasets were successfully loaded into SQLite, database row counts were verified, foreign-key checks passed and all ten analytical SQL queries executed successfully.


## 10. Final Verification and Official Deliverables

### Additional Data Cleaning Checks

The final verification confirmed:

- NAV records are already sorted by AMFI code and date.
- Transaction types are SIP, Lumpsum and Redemption.
- All transaction amounts are positive.
- KYC statuses are Verified and Pending.
- Expense ratios range from 0.55% to 1.64%.
- No expense ratios fall outside the required 0.1% to 2.5% range.

### SQL Execution Verification

All ten analytical SQL queries were executed again after the official filename was adopted.

**Result: 10/10 queries passed.**

### Final Deliverable Files

| Deliverable | Project path |
|---|---|
| SQLite schema | sql/schema.sql |
| Analytical SQL queries | sql/queries.sql |
| Database loading script | scripts/load_data_to_sqlite.py |
| SQL execution script | scripts/run_sql_queries.py |
| SQLite database | data/db/bluestock_mf.db |
| Data dictionary | docs/data_dictionary.md |
| Data dictionary CSV | docs/data_dictionary.csv |

### Database Verification

- 11 application tables created.
- 87,533 source records loaded.
- 1,306 date dimension records.
- All source row-count comparisons passed.
- Zero foreign-key errors.

### Privacy and Version Control

The SQLite database, private investor-level transactions, source datasets and generated reports remain excluded from public GitHub.

The project source code and documentation are maintained in GitHub.

**Final Status:** Day 2 technical development and verification completed on 21 December 2026.

