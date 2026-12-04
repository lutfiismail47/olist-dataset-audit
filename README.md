# Olist Dataset Audit

A Python-based data quality and relational integrity audit for the Brazilian E-Commerce Public Dataset by Olist.

The scripts verify primary and foreign keys, null values, cardinality, functional dependencies, normalization issues, payment/item consistency, and geolocation aggregates. The audit output is collected in `hasil_audit.txt`.

## Dataset

Place the Olist CSV files in a local directory before running the audit.

The scripts use glob patterns, so the following standard filenames are supported:

- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `product_category_name_translation.csv`
- `geolocation_agg.csv`

The raw dataset and the aggregated geolocation file are not committed to this repository.

## Requirements

- Python 3
- pandas
- Bash

The repository includes a pre-created virtual environment at `venv_olist/`, although creating a fresh environment is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas
```

## Running the Audit

Run the audit script with the directory containing the CSV files:

```bash
chmod +x run_audit.sh
./run_audit.sh /path/to/olist/csv
```

The script executes every numbered Python script in sequence and writes the complete report to `hasil_audit.txt`.

A single audit script can also be run independently:

```bash
python3 01_audit_kualitas_data.py /path/to/olist/csv
```

## Audit Coverage

### `01_audit_kualitas_data.py`

Performs the main quality audit:

- Row shapes, null counts, unique values, and column lengths
- Duplicate rows
- Primary-key uniqueness
- Foreign-key orphan checks
- Cardinality distributions
- Null patterns by order status
- ZIP-code formatting
- Functional dependencies
- Product and review anomalies
- Item price and freight consistency

### `02_audit_tambahan.py`

Checks additional relationship and consistency rules:

- Multiple locations associated with one customer
- Orders without payments or items
- Undefined payment types
- Duplicate reviews
- Payment and item-value mismatches
- Seller ZIP/state conflicts
- Seller city formatting

### `03_uji_fd_ulasan.py`

Examines review and customer functional dependencies:

- Duplicate `review_id` consistency
- Whether review attributes differ across duplicate IDs
- Whether `customer_id` determines customer profile fields

### `04_uji_fd_normalisasi.py`

Tests normalization and functional dependencies across the dataset:

- Customer and seller location dependencies
- Partial dependencies in orders, items, and payments
- Review identifier consistency
- Product-category dependencies
- Atomicity issues in city and review text fields
- Redundant ZIP/state and review data estimates

### `05_profil_relasi.py`

Profiles relationships between products, sellers, customers, and orders:

- Unordered products
- Sellers with no item records
- Repeated products in an order
- Orders containing multiple sellers or products
- Products sold by multiple sellers

### `06_profil_geolocation_agg.py`

Validates the aggregated geolocation data:

- ZIP-code uniqueness and null values
- Customer and seller ZIP coverage
- Latitude and longitude bounds
- ZIP codes associated with multiple states
- State mismatches with customer and seller records
- Geolocation city and coordinate anomalies

## Repository Structure

```text
01_audit_kualitas_data.py
02_audit_tambahan.py
03_uji_fd_ulasan.py
04_uji_fd_normalisasi.py
05_profil_relasi.py
06_profil_geolocation_agg.py
run_audit.sh
hasil_audit.txt
venv_olist/
```

## Example Findings

An earlier run is saved in `hasil_audit.txt`. It reported findings such as:

- 814 duplicate review IDs
- 775 orders without items
- 382 order item/payment mismatches
- 610 products without category information
- 157 customer ZIP prefixes missing from the geolocation aggregate
- 23 seller ZIP/state mismatches against the geolocation data
- 11 aggregated coordinates outside the configured Brazil latitude/longitude bounds

Results depend on the exact dataset version and the generated `geolocation_agg.csv` file.
