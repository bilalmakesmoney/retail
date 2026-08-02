# Stoqz RetailPilot

**Stoqz** is an AI‑powered retail forecasting dashboard built for a hackathon demo. It ingests sales CSV files, trains lightweight predictive models, and displays real‑time KPIs, inventory status, reorder suggestions, and recent prediction accuracy.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running the Backend](#running-the-backend)
  - [Running the Frontend](#running-the-frontend)
- [API Endpoints](#api-endpoints)
- [Dashboard UI](#dashboard-ui)
- [Training & Prediction Flow](#training--prediction-flow)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Stoqz provides a polished, dark‑theme dashboard that visualizes:

- **Revenue, stock, and reorder KPIs** with day‑over‑day changes.
- **Sales trend** for the past week.
- **Inventory health** per product category.
- **Reorder recommendations** driven by tomorrow’s model forecasts.
- **Recent predictions** compared against actual sales, with an accuracy metric.

The backend is a FastAPI service backed by SQLite; the frontend is a Next.js (React) app using Tailwind CSS for styling.

---

## Features

- CSV upload & automatic data ingestion.
- On‑demand model re‑training after each upload.
- Real‑time KPI calculations.
- Dynamic accuracy scoring based on the latest predictions.
- Dark‑mode UI with smooth micro‑animations and premium design.
- Easy to extend with new product categories or custom ML models.

---

## Tech Stack

| Layer | Technology |
| ----- | ---------- |
| **Backend** | FastAPI, SQLAlchemy, SQLite, scikit‑learn (lightweight models) |
| **Frontend** | Next.js (React), Tailwind CSS, TypeScript, Lucide icons |
| **Dev Tools** | Poetry/venv, Git, Docker (optional) |

---

## Getting Started

### Prerequisites

- Python 3.10+ (virtual‑env recommended)
- Node.js 18+ and npm
- Git (already initialized in the repo)

### Installation

```bash
# Clone the repo (if not already)
# git clone <repo-url>
# cd hackathon

# Backend setup
python -m venv venv
source venv/Scripts/activate  # Windows PowerShell
pip install -r backend/requirements.txt

# Frontend setup
cd frontend
npm install
```

### Running the Backend

```bash
# From the repo root
cd backend
uvicorn app.main:app --reload  # http://127.0.0.1:8000
```

The API includes:
- `POST /upload` – upload a sales CSV.
- `GET /dashboard/metrics` – retrieve KPI JSON for the UI.
- `POST /predictions` – trigger model re‑training/prediction generation.

### Running the Frontend

```bash
# From the repo root
cd frontend
npm run dev   # http://localhost:3000
```

Open the URL in a browser; the dashboard will show a loading screen (Stoqz branding) while pulling metrics.

---

## API Endpoints

| Method | Path | Description |
| ------ | ---- | ----------- |
| `POST` | `/upload` | Accepts a CSV file with columns: `product_name, sku, category, quantity_sold, unit_cost, current_stock, reorder_point, sale_date` |
| `GET` | `/dashboard/metrics` | Returns JSON containing KPIs, sales trend, inventory status, reorder items, recent predictions, and recommendations |
| `POST` | `/predictions` | Generates tomorrow’s demand forecasts for all products (used after each upload) |
| `GET` | `/summary` | Simple summary of total products, order units, high‑risk items, and average confidence |
| `GET` | `/alerts` | Returns high‑severity reorder alerts |
| `GET` | `/top-products` | Top 5 products by predicted demand |
| `POST` | `/restock` | Adjust stock levels for a product (used by the UI) |

---

## Dashboard UI

- **Loading Screen** – dark background `#0c0d10` with a spinning indigo loader and the text *Loading Stoqz…*.
- **Sidebar** – brand logo, navigation links (Dashboard, Inventory, Predictions, AI Assistant).
- **KPI Cards** – revenue, stock, reorder count, and accuracy with change percentages.
- **Sales Trend Chart** – simple line chart of daily revenue.
- **Inventory Status** – donut/pie representation per category.
- **Reorder Table** – items needing replenishment with suggested order quantities.
- **Recent Predictions** – side‑by‑side view of predicted vs. actual sales, colored by status (Accurate, Under, Over, Pending).

---

## Training & Prediction Flow

1. **Upload CSV** – data is saved into `SaleRecord` SQLite table.
2. **Trigger `/predictions`** – the service reads the latest sales range, trains a lightweight model per product, and writes `PredictionRecord` rows for tomorrow’s forecast.
3. **Dashboard fetches `/dashboard/metrics`** – calculations include the new predictions, compute accuracy, and update UI.

---

## Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/awesome‑feature`).
3. Ensure code passes linting & tests (`pytest` for backend, `npm test` for frontend).
4. Submit a pull request with a clear description of changes.

---

## License

This project is provided for hackathon demonstration purposes and is **MIT licensed**.

---

*Happy forecasting with Stoqz!*
