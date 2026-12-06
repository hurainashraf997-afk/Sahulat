# Sahulat 10 — Streamlit Dashboard

## Files
- `app.py` — complete interactive dashboard
- `customers_cleaned.csv` — cleaned customer data
- `bookings_cleaned.csv` — cleaned booking data
- `payments_cleaned.csv` — cleaned payment data
- `requirements.txt` — Python dependencies

## Run in VS Code (Windows)

1. Extract this ZIP file.
2. Open the extracted `Sahulat_10_Dashboard` folder in VS Code.
3. Open Terminal → New Terminal.
4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```bash
   python -m streamlit run app.py
   ```

6. Streamlit will open the dashboard in your browser. If it does not, open the Local URL printed in the terminal (usually `http://localhost:8501`).

## Notes
- Keep all three CSV files in the same folder as `app.py`.
- The dashboard reads the supplied cleaned datasets directly.
- The display standardizes `KHI` as `Karachi`, and `Jazzcash` / `Jazz Cash` as `JazzCash`, without editing the CSV files.
- The 25 bookings without matching customer IDs are retained and shown in the Data Quality tab.
