# Olist dataset audit

Python (pandas) scripts that audit the Brazilian E-Commerce Public Dataset by Olist before any database design: primary and foreign keys, missing values, duplicates, cardinalities, functional dependencies, and normalization problems. The output is saved in `hasil_audit.txt`.

The resulting schema, import, validation, anomaly tests, and index benchmark are in a companion repository: <https://github.com/lutfiismail47/olist-dataset-scripts>.

## Dataset and license

The dataset is not included. Download it from Kaggle: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Olist and A. Sionek), distributed under **CC BY-NC-SA 4.0**. Use it for non-commercial purposes and credit the source. Do not commit the CSV files to this repository.

`hasil_audit.txt` quotes a few rows of the dataset (duplicate review records) as examples; they remain subject to the dataset license.

Place these files in one folder (the scripts match file names by suffix):

- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `product_category_name_translation.csv`
- `olist_geolocation_agg.csv` (only for script 06; see below)

## Requirements

- Python 3 (3.12.3 was used) and pandas 3.1.2
- Bash (only for `run_audit.sh`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas
```

## Run

```bash
chmod +x run_audit.sh
./run_audit.sh /path/to/olist-csv      # runs 01 to 06 and writes hasil_audit.txt
python3 04_uji_fd_normalisasi.py /path/to/olist-csv   # or run a single script
```

All scripts read every column as text and work on the **raw** CSV files, so the counts are those of the source data before any cleaning.

### Geolocation file (script 06)

Script 06 reads an aggregated geolocation file with one row per zip prefix. It is created from the raw `olist_geolocation_dataset.csv` by `agregasi_geolocation.py` in the companion repository, which also writes `geolocation_profil.txt` (row count, exact duplicate rows, zip codes with more than one city spelling or state):

```bash
python3 agregasi_geolocation.py olist_geolocation_dataset.csv   # writes olist_geolocation_agg.csv
```

Put `olist_geolocation_agg.csv` in the same folder as the other CSV files. Without it, script 06 stops with an error. The raw-file counts reported in the paper for geolocation (1,000,163 rows; 261,831 exact duplicates) come from `geolocation_profil.txt`, not from `hasil_audit.txt`.

## What each script checks

| Script | Checks |
|---|---|
| `01_audit_kualitas_data.py` | Shapes, nulls, distinct values, duplicate rows; primary-key uniqueness; foreign-key orphans; cardinalities; nulls by order status; zip formatting; functional dependencies of locations; products and review anomalies; item price versus payment consistency |
| `02_audit_tambahan.py` | Customers with several locations (e.g. `customer_unique_id -> zip`); orders without payments or items; undefined payment types; duplicate reviews; seller zip/state conflicts and city formatting |
| `03_uji_fd_ulasan.py` | Whether review attributes differ among rows that share a `review_id`; whether `customer_id` determines the customer profile |
| `04_uji_fd_normalisasi.py` | Functional dependency tests as (violating determinant values, distinct determinant values): customer and seller location, `order_items` and `order_payments` dependencies, review attributes, product categories; non-atomic city cells; seller zip codes also present in the customer data |
| `05_profil_relasi.py` | Products and sellers without orders, repeated products in an order, orders with several sellers, products sold by several sellers |
| `06_profil_geolocation_agg.py` | Coverage of customer and seller zip prefixes in the aggregated geolocation file, coordinate bounds, zip prefixes with several states |

A functional dependency X -> Y is tested by counting the values of X that map to more than one distinct value of Y. Zero violations means the dependency holds **in this data**; it does not prove it for all Olist orders.

## Findings used in the paper

| Finding | Source |
|---|---|
| `zip -> state` (customers): 0 of 14,994; `zip -> city`: 39 of 14,994 | `04` and `01` |
| `customer_unique_id -> zip`: 250 of 96,096 | `04` and `02` |
| `zip -> state` (sellers): 17 of 2,246 | `04` and `01` |
| `review_id -> review attributes`: 0 of 98,410 (0 of 789 duplicated ids) | `04` and `03` |
| 814 duplicated review records; 789 `review_id` used by more than one order (at most 3); 547 orders with more than one `review_id` | `01` and `04` |
| 775 orders without items, 1 without payment, 768 without review | `01` |
| 610 products without a category; 2 categories used by products but missing from the translation file | `01` |
| 8 delivered orders without a delivery date | `01` |
| Non-atomic city cells: 19 in sellers, 1 in customers | `04` |
| 3,095 sellers, 3,004 of them with a zip prefix that also occurs in the customer data (91 do not) | `04` |
| `(order_id, seller_id) -> shipping_limit_date` and `(order_id, product_id, seller_id) -> price`: 0 violations | `04` |

Other results in `hasil_audit.txt` (for example 382 orders whose item and freight total differs from the payment total) are not used in the paper.

## Notes

- Results depend on the exact dataset version.
- The saved `hasil_audit.txt` comes from one run of `run_audit.sh`.
