# BuyerMatch

A Streamlit + Python application for matching buyer requirements with artisan product listings stored in an existing Supabase project.

## Important safety notes

- This project is designed to reuse your existing `artisans`, `products`, and `enquiries` tables.
- It does not create, drop, truncate, or migrate any database table.
- It uses the Supabase anon/publishable key and respects Row Level Security (RLS).
- Never put a Supabase service-role key in this project.
- Your current policies allow anonymous product reads, but artisan profile reads require authentication.
- No enquiry policies were returned during inspection. Enquiry writes are intentionally not implemented.
- The database inspection showed no foreign-key constraints for the three tables. The app does not assume one exists.

## 1. Install Python

Install Python 3.11 or newer if it is not already installed. During installation on Windows, select **Add Python to PATH**.

## 2. Open the project

1. Extract the `BuyerMatch.zip` file.
2. Open the extracted `BuyerMatch` folder in VS Code.
3. Open Terminal > New Terminal.

## 3. Create a virtual environment (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Configure Supabase

1. In Supabase, open Project Settings > API (or the API Keys section).
2. Copy the Project URL.
3. Copy the anon/public/publishable key. Do not use the service-role/secret key.
4. In the project folder, make a copy of `.env.example` and name the copy `.env`.
5. Put your values in `.env`:

```env
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_ANON_KEY=YOUR_PUBLIC_ANON_OR_PUBLISHABLE_KEY
```

Keep `.env` private. It is excluded by `.gitignore`.

## 5. Run the tests

```powershell
python -m pytest -q
```

These tests validate the local matching algorithm. They do not test your live Supabase connection.

## 6. Run BuyerMatch

```powershell
streamlit run app.py
```

Streamlit will print a local address, usually `http://localhost:8501`. Open it in your browser.

## Matching logic

The total score is out of 100:

| Criterion | Maximum |
|---|---:|
| Product relevance | 30 |
| Budget compatibility | 25 |
| Production capacity | 15 |
| Delivery compatibility | 15 |
| Preferred craft | 10 |
| Availability | 5 |
| **Total** | **100** |

The budget check uses **unit price × required quantity**, not unit price alone.

A listing is marked eligible only when:
- product relevance is detected;
- total order cost is within the buyer's total budget;
- capacity is known and meets the quantity;
- delivery time is known and meets the deadline; and
- availability is explicitly `true`.

Other listings may appear separately with reasons why they do not meet all requirements. Missing data is not silently treated as a pass.

## Existing RLS policies and limitations

From the supplied database inspection:

- `artisans`: authenticated users can read; a user can insert/update a profile where `auth.uid() = id`.
- `products`: anonymous and authenticated users can read; authenticated artisans can insert products where `auth.uid() = artisan_id`.
- `enquiries`: no policies were returned.

Consequences:
- Anonymous buyers can load products.
- Artisan profile data is not fetched for anonymous buyers.
- Artisan sign-in uses Supabase Auth. The artisan account UUID must match `artisans.id` and `products.artisan_id` for the existing policies to work.
- Product insert is attempted only after sign-in and remains subject to RLS.
- Enquiry reads may be denied. Enquiry creation and updates are disabled until the table's identity/relationship design and RLS policies are reviewed.

## Troubleshooting

**Products do not load:** check the Supabase URL, anon key, internet connection, and the public product SELECT policy.

**Artisan sign-in fails:** confirm that the user exists in Supabase Authentication and that the email/password are correct.

**Artisan profile cannot be saved:** the existing policy requires the signed-in user's UUID to equal `artisans.id`.

**Product insert fails:** the existing policy requires `auth.uid()` to equal `products.artisan_id`. Also confirm the product table's required columns and defaults.

**Enquiries are inaccessible:** this is expected until suitable RLS policies are designed and approved.

## Project structure

```text
BuyerMatch/
├── app.py
├── backend/
│   ├── __init__.py
│   ├── database.py
│   ├── matching_engine.py
│   └── ui.py
├── tests/
│   └── test_matching_engine.py
├── .streamlit/
│   └── config.toml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```
