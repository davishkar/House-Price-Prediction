# 🏡 House Price Predictor

A full-stack Machine Learning web application that predicts residential property prices using **Linear Regression**, built with **Flask**, **MySQL**, and a premium **Claymorphism + Skeuomorphism** UI design.

---

## 📸 Features at a Glance

| Module | Features |
|---|---|
| 🔐 **Authentication** | Register, Login, Logout, Password hashing (Werkzeug), Session management, Role-based access (User / Admin) |
| 🔮 **Prediction** | Real-time ML price prediction in ₹, result card with animation, PDF report download, Save to favorites |
| 📊 **Dashboard** | Stat cards (total predictions, avg price, saved, member since), recent predictions table |
| 🕘 **History** | Paginated prediction history, favorites filter, delete individual or clear all |
| 📈 **Analytics** | Chart.js charts — predictions by furnishing, avg price by bedrooms, predictions over time |
| 👤 **Profile** | Letter-based avatar, user stats, change password |
| 🛡️ **Admin Panel** | User management table, toggle admin role, delete users, daily prediction count |
| 🤖 **Model Info** | Algorithm details, dataset info, performance metrics, pipeline diagram |
| 📄 **PDF Reports** | Auto-generated, styled property report with price breakdown using ReportLab |

---

## 🗂️ Project Structure

```
House-Price-Prediction/
│
├── app/                            # Flask application package
│   ├── __init__.py                 # App factory, extensions, filters, error handlers
│   ├── config.py                   # MySQL & secret key configuration
│   ├── models.py                   # SQLAlchemy models: User, Prediction
│   │
│   ├── auth/                       # Authentication blueprint
│   │   ├── __init__.py
│   │   └── routes.py               # /auth/register, /auth/login, /auth/logout
│   │
│   ├── main/                       # Core app blueprint
│   │   ├── __init__.py
│   │   └── routes.py               # Dashboard, Predict, History, Analytics, Profile, PDF
│   │
│   ├── admin/                      # Admin blueprint
│   │   ├── __init__.py
│   │   └── routes.py               # /admin/dashboard, user management
│   │
│   ├── ml/                         # ML integration
│   │   ├── __init__.py
│   │   └── predictor.py            # Lazy-loads model.joblib + preprocessor.joblib
│   │
│   ├── templates/                  # Jinja2 HTML templates
│   │   ├── base.html               # Master layout (sidebar, topbar, flash messages)
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── main/
│   │   │   ├── dashboard.html
│   │   │   ├── predict.html
│   │   │   ├── history.html
│   │   │   ├── analytics.html
│   │   │   ├── profile.html
│   │   │   └── model_info.html
│   │   ├── admin/
│   │   │   └── dashboard.html
│   │   └── errors/
│   │       ├── 403.html
│   │       └── 404.html
│   │
│   └── static/
│       ├── css/
│       │   ├── style.css           # Global clay/skeu design system
│       │   └── auth.css            # Auth page styles
│       └── js/
│           └── charts.js           # Chart.js chart configurations
│
├── src/                            # ML pipeline scripts
│   ├── data_loader.py              # CSV loading + train/test split
│   ├── preprocess.py               # Preprocessor class (ColumnTransformer)
│   └── train.py                    # End-to-end training script
│
├── data/
│   └── raw/
│       └── Housing.csv             # Kaggle Housing dataset (545 records)
│
├── notebooks/                      # Jupyter notebooks for EDA
│
├── model.joblib                    # Trained LinearRegression model
├── preprocessor.joblib             # Fitted ColumnTransformer (scaler + encoders)
│
├── app.py                          # Entry point — runs create_app()
├── setup_db.py                     # One-time MySQL database creator
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🧠 Machine Learning Pipeline

### Dataset
- **Source:** Kaggle — House Sales Prediction
- **Records:** 545 house listings
- **Target:** `price` (in ₹)

### Feature Types

| Feature | Type | Encoding |
|---|---|---|
| `area` | Numeric | StandardScaler |
| `bedrooms` | Numeric | StandardScaler |
| `bathrooms` | Numeric | StandardScaler |
| `stories` | Numeric | StandardScaler |
| `parking` | Numeric | StandardScaler |
| `mainroad` | Binary (yes/no) | OrdinalEncoder |
| `guestroom` | Binary (yes/no) | OrdinalEncoder |
| `basement` | Binary (yes/no) | OrdinalEncoder |
| `hotwaterheating` | Binary (yes/no) | OrdinalEncoder |
| `airconditioning` | Binary (yes/no) | OrdinalEncoder |
| `prefarea` | Binary (yes/no) | OrdinalEncoder |
| `furnishingstatus` | Categorical (3 classes) | OneHotEncoder |

### Pipeline Flow

```
Raw CSV
   │
   ├── Numeric features   → StandardScaler
   ├── Binary features    → OrdinalEncoder
   └── furnishingstatus   → OneHotEncoder
               │
               ▼
      ColumnTransformer
               │
               ▼
      LinearRegression
               │
               ▼
      Predicted Price (₹)
```

### Model Performance

| Metric | Value |
|---|---|
| Algorithm | Linear Regression |
| Train/Test Split | 80% / 20% |
| R² Score | ~0.65 |
| Training Samples | 436 |
| Test Samples | 109 |

### Serialized Artifacts

| File | Description |
|---|---|
| `model.joblib` | Trained `sklearn.linear_model.LinearRegression` |
| `preprocessor.joblib` | Fitted `sklearn.compose.ColumnTransformer` |

> ⚠️ Both artifacts must exist before running the app. Run `python src/train.py` to generate them.

---

## 🗄️ Database Schema

### `users` table

| Column | Type | Description |
|---|---|---|
| `id` | INT PK | Auto-increment primary key |
| `username` | VARCHAR(80) | Unique username |
| `email` | VARCHAR(120) | Unique email address |
| `password_hash` | VARCHAR(255) | Werkzeug hashed password |
| `role` | VARCHAR(20) | `'user'` or `'admin'` |
| `created_at` | DATETIME | Account creation timestamp |

### `predictions` table

| Column | Type | Description |
|---|---|---|
| `id` | INT PK | Auto-increment primary key |
| `user_id` | INT FK | References `users.id` |
| `area` | FLOAT | Property area in sq ft |
| `bedrooms` | INT | Number of bedrooms |
| `bathrooms` | INT | Number of bathrooms |
| `stories` | INT | Number of stories |
| `mainroad` | VARCHAR(5) | yes / no |
| `guestroom` | VARCHAR(5) | yes / no |
| `basement` | VARCHAR(5) | yes / no |
| `hotwaterheating` | VARCHAR(5) | yes / no |
| `airconditioning` | VARCHAR(5) | yes / no |
| `parking` | INT | Number of parking spaces |
| `prefarea` | VARCHAR(5) | yes / no |
| `furnishingstatus` | VARCHAR(20) | unfurnished / semi-furnished / furnished |
| `predicted_price` | FLOAT | ML model output price in ₹ |
| `is_saved` | BOOLEAN | Favourited by user |
| `created_at` | DATETIME | Prediction timestamp |

---

## 🚀 Setup & Installation

### Prerequisites

- Python 3.10+
- XAMPP (MySQL running on port 3306)
- Git

### Step 1 — Clone the Repository

```bash
git clone https://github.com/your-username/House-Price-Prediction.git
cd House-Price-Prediction
```

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

**Key packages:**

```
flask               # Web framework
flask-sqlalchemy    # ORM for MySQL
flask-login         # Session management
pymysql             # MySQL connector
werkzeug            # Password hashing
scikit-learn        # ML pipeline
pandas / numpy      # Data processing
joblib              # Model serialization
reportlab           # PDF generation
```

### Step 3 — Train the ML Model

```bash
python src/train.py
```

This creates:
- `model.joblib`
- `preprocessor.joblib`

### Step 4 — Set Up the MySQL Database

> Make sure XAMPP MySQL is running before this step.

```bash
python setup_db.py
```

Output: `[OK] Database "house_price_db" is ready on localhost:3306`

> This creates the `house_price_db` database. Flask-SQLAlchemy will auto-create the tables on first run.

### Step 5 — Run the Application

```bash
python app.py
```

Open your browser and navigate to: **http://localhost:5000**

---

## 🔐 Authentication & Roles

### Registration

- Go to `/auth/register`
- Fill in username, email, and password (min. 6 characters)
- **The first user to register automatically becomes Admin**
- All subsequent users get the `user` role

### Login

- Go to `/auth/login`
- Enter email and password
- Check "Remember Me" for persistent sessions

### Role-Based Access

| Route | User | Admin |
|---|---|---|
| `/dashboard` | ✅ | ✅ |
| `/predict` | ✅ | ✅ |
| `/history` | ✅ | ✅ |
| `/analytics` | ✅ | ✅ |
| `/profile` | ✅ | ✅ |
| `/model-info` | ✅ | ✅ |
| `/admin/dashboard` | ❌ | ✅ |
| `/admin/delete-user` | ❌ | ✅ |
| `/admin/toggle-admin` | ❌ | ✅ |

---

## 🌐 API Routes Reference

### Auth Blueprint (`/auth`)

| Method | Route | Description |
|---|---|---|
| GET/POST | `/auth/register` | New user registration |
| GET/POST | `/auth/login` | User login |
| GET | `/auth/logout` | Logout and redirect to login |

### Main Blueprint (`/`)

| Method | Route | Description |
|---|---|---|
| GET | `/` | Redirect to dashboard or login |
| GET | `/dashboard` | User dashboard with stats |
| GET/POST | `/predict` | Prediction form + result |
| GET | `/history` | Paginated prediction history |
| GET | `/toggle-save/<id>` | Toggle ❤️ favorite on a prediction |
| GET | `/delete-prediction/<id>` | Delete a specific prediction |
| GET | `/clear-history` | Delete all predictions for current user |
| GET | `/analytics` | Charts and statistics |
| GET | `/profile` | User profile page |
| POST | `/profile/change-password` | Update password |
| GET | `/model-info` | ML model details |
| GET | `/download-report/<id>` | Download PDF prediction report |

### Admin Blueprint (`/admin`)

| Method | Route | Description |
|---|---|---|
| GET | `/admin/dashboard` | Admin overview + user table |
| GET | `/admin/delete-user/<id>` | Delete a user and their data |
| GET | `/admin/toggle-admin/<id>` | Promote/demote user to admin |

---

## 🎨 Design System

The UI uses a blend of **Claymorphism** and **Skeuomorphism** design languages:

### Claymorphism Elements
- Thick coloured bottom shadows creating a 3D lifted effect
- Pastel gradient backgrounds per card type
- Heavily rounded corners (18–28px border-radius)
- Soft, puffy interactive toggles with bounce animations

### Skeuomorphism Elements
- Inset/recessed input fields mimicking physical depth
- Multi-layer box shadows with inner highlights
- Physical-looking toggle switches with rounded knobs
- Paper-texture background with subtle noise overlay
- Embossed typography with top-highlight text-shadows

### Color Palette

| Token | Hex | Usage |
|---|---|---|
| Clay Orange | `#ff8c42` | Primary CTAs, active nav, badges |
| Clay Green | `#5cb85c` | Success states, checked toggles |
| Clay Blue | `#4ea8de` | Stat cards, links |
| Clay Purple | `#a97bbe` | Stat cards, charts |
| Clay Cream | `#fdf6ee` | Card backgrounds |
| Clay BG | `#e8d5c4` | Page background |
| Text Dark | `#3b2a1a` | Primary text |
| Text Mid | `#6b4f38` | Secondary text |

### Typography
- **Font:** [Nunito](https://fonts.google.com/specimen/Nunito) (weights: 400, 600, 700, 800, 900)

---

## 📄 PDF Report

After making a prediction, click **📄 Download PDF Report** to get a styled A4 report containing:

- Report header with timestamp and username
- Property details table (all 12 features)
- Predicted price in both Lakh/Crore format and raw ₹ value
- Model and dataset attribution footer

Generated using **ReportLab** in-memory (no temp files on disk).

---

## 📈 Analytics Charts (Chart.js)

| Chart | Type | Description |
|---|---|---|
| Predictions by Furnishing | Bar | Count of predictions per furnishing status |
| Avg Price by Bedrooms | Bar | Average predicted price per bedroom count |
| Predictions Over Time | Line | Daily prediction count for last 30 days |

---

## ⚙️ Configuration

Edit `app/config.py` to customize:

```python
class Config:
    SECRET_KEY = 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:PASSWORD@localhost:3306/house_price_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

For a different MySQL password, update the URI:

```
mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/house_price_db
```

---

## 🧪 Retraining the Model

To retrain on a modified dataset:

```bash
# Edit data/raw/Housing.csv if needed
python src/train.py
```

The script outputs:
```
Training complete.
R2 Score: 0.6512
Model saved to model.joblib
Preprocessor saved to preprocessor.joblib
```

---

## 🛠️ Tech Stack Summary

| Layer | Technology | Version |
|---|---|---|
| Language | Python | 3.10+ |
| Web Framework | Flask | 3.0.0 |
| ORM | Flask-SQLAlchemy | 3.1.1 |
| Auth | Flask-Login + Werkzeug | 0.6.3 |
| Database | MySQL (XAMPP) | 8.x |
| DB Driver | PyMySQL | 1.1.0 |
| ML | scikit-learn | Latest |
| Data | pandas, numpy | Latest |
| PDF | ReportLab | 4.x |
| Charts | Chart.js | 4.4.0 (CDN) |
| CSS | Vanilla CSS | — |
| Fonts | Google Fonts (Nunito) | — |
| Serialization | joblib | Latest |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -m 'Add your feature'`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📜 License

This project is for educational and portfolio purposes.

---

> Built with ❤️ using Flask · scikit-learn · MySQL · Chart.js
