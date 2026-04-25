# Tech Threads – Outfit Match 
### Version 4 | AI-Powered Outfit Recommendation & Trend Analysis System

---

## What is Tech Threads?

Tech Threads is a full-stack, ML-powered outfit recommendation system. You input your outfit details, mood and event. The app fetches your real-time local weather, pulls live Google Trends data for your region, and computes a match percentage between what you're wearing and what's actually trending right now. It then gives you specific, data-backed suggestions to improve your score — all powered by ML models that get smarter with every session.

---

## How It Works

1. Enter your location and email
2. Select your mood and event
3. Choose outfit type — Dress or Top+Bottoms
4. Upload a photo — garment type and colour are auto-detected via Gemini vision with a PIL fallback
5. Get your match percentage, trend score, ML score and personalised suggestions
6. Rate the result — your rating feeds back into the model
7. Receive a full summary to your email via SMTP

---

## Features

### Hybrid Scoring Engine
The final match % is not a single model's output. It's a weighted blend of two independent signals:

- **Trend Score** — live Pytrends keyword popularity, keywords generated dynamically from mood, event, temperature and garment attributes, batched in groups of 5, geo-localised via OpenCage country code, queried against 3-month Google Trends data. Matched via exact word overlap and difflib fuzzy matching. Weighted — dress keywords 2x, fabrics 1.5x, length 1x. Contextual boosts (+7 for party/wedding/date events, +5 for weather-appropriate fabrics) and penalties (-3 for hot fabrics below 10°C or cold fabrics above 28°C).
- **ML Score** — Random Forest Regressor trained on all accumulated user entries. Full categorical feature set OneHotEncoded, MAE evaluated on train/test split, retrained on full dataset before each inference.

Both signals run every session. One weighted score comes out.

---

### K-Means Clustering — Built From Scratch
Not sklearn. Implemented entirely in NumPy:

- `kMeans_init_centroids` — random centroid initialisation via permutation
- `find_closest_centroids` — Euclidean distance (`np.linalg.norm`) from every point to every centroid
- `compute_centroids` — mean of all assigned points per cluster, random re-init if a cluster empties
- `run_kMeans` — iterates assignment → recompute for 10 cycles

Feature matrix: OneHotEncoded mood, event, DRESS_TOP, fabric and colour — horizontally stacked with weather min-max normalised to 0–1 so it doesn't dominate distance calculations. K=3. Trendy / Neutral / Non-Trendy assigned dynamically — whichever cluster has the highest average match % becomes Trendy. The model decides. Not a hardcoded rule.

---

### AI Image Detection + Handwritten PIL Fallback
Upload a photo of your outfit:

- **Primary** — Gemini vision model detects garment type and colour
- **Fallback** — PIL loads image, resizes to 80×80, casts pixels to float, masks near-white (min channel >210) and near-black (max channel <25) to strip background noise, averages remaining RGB values, maps to nearest named colour via Euclidean distance in RGB space across a hardcoded palette
- MD5 hash of raw image bytes cached in session state — detection runs once per unique upload regardless of which path executes
- Result pre-populates the selectbox — user can override if needed

---

### Weather-Aware Suggestions
Suggestions pulled from the Trendy cluster are filtered by temperature band:

| Range | Band |
|---|---|
| ≤ 12°C | Cold |
| 10–20°C | Mild |
| 20°C+ | Warm |

Applied as a SQL `BETWEEN` clause on the Trendy comparison query. A suggestion generated from a 38°C Dubai session will never surface for a 4°C user.

---

### Star Rating Feedback Loop
`st.feedback("stars")` captures a 1–5 rating per session. Written to `USER_RATING` in SQLite. Feeds back into Random Forest training data on the next run. The model learns from explicit user signal, not just its own predictions.

---

### Real Data Collection
Every session adds a new entry to the database — outfit attributes, weather, match percentage, user rating. 300+ real user entries collected and logged manually over time. Each Random Forest retrain has more signal than the last. The model gets smarter every day.

---

### Non-Destructive Database Migrations
Schema changes run via `ALTER TABLE ... ADD COLUMN` inside try/except. If the column exists it's a no-op. Existing rows are never touched. Data survives across versions.

> V2 ran `DROP TABLE IF EXISTS` at startup — wiping the entire database every session. That's gone.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit, glassmorphism CSS |
| Backend | Python, SQLite |
| ML Model | scikit-learn Random Forest Regressor |
| Clustering | Custom NumPy K-Means (from scratch) |
| Trend Data | Pytrends (Google Trends API) |
| Weather | OpenWeatherMap API |
| Geocoding | OpenCage API |
| Image Detection | Gemini Vision + PIL fallback |
| Analytics | Power BI |
| Email | SMTP via Gmail |

---

## Version History

| Version | Key Changes |
|---|---|
| V1 | SQLite schema, Pytrends integration, rule-based scoring, Tkinter UI |
| V2 | TensorFlow neural net fallback (Dense 120→40→1), K-means on match % only, difflib fuzzy matching |
| V3 | Streamlit UI, Random Forest replaces TensorFlow, hybrid scoring engine, Power BI dashboard |
| V4 | K-means rebuilt on full feature matrix, Gemini vision + PIL fallback, star ratings, weather-banded suggestions, non-destructive migrations, 300+ real entries |

---

## Installation

```bash
git clone https://github.com/varsha-m2006/techthreads
cd techthreads
pip install -r requirements.txt
streamlit run app.py
```

---

## Environment Variables

Create a `.env` file in the root directory:

```env
OPENWEATHERAPI=your_openweathermap_key
OPENCAGEAPI=your_opencage_key
EMAIL=your_gmail_address
PASSWORD=your_gmail_app_password
```

---

## Project Structure

```
techthreads/
│
├── app.py              # Streamlit frontend, UI logic, session state
├── backend.py          # ML models, K-means, scoring engine, DB logic
├── V3.db               # SQLite database
├── background.jpg      # UI background
├── banner.png          # App banner
├── .env                # API keys (not committed)
└── requirements.txt    # Dependencies
```

---

## Author

**Varsha Murugesan**  
BEng(Hons) Robotics, Automotive and Interactive Systems  
Heriot-Watt University Dubai


[![GitHub](https://img.shields.io/badge/GitHub-varsha--m2006-black?style=flat&logo=github)](https://github.com/varsha-m2006)
