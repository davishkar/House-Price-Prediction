import os, sys, joblib, pandas as pd

# Locate root of the project (two levels up from app/ml/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR  = os.path.join(BASE_DIR, 'src')

# Make sure the Preprocessor class can be found when joblib unpickles
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

MODEL_PATH       = os.path.join(BASE_DIR, 'model.joblib')
PREPROCESSOR_PATH = os.path.join(BASE_DIR, 'preprocessor.joblib')

_model        = None
_preprocessor = None


def _load():
    global _model, _preprocessor
    if _model is None:
        _model        = joblib.load(MODEL_PATH)
        _preprocessor = joblib.load(PREPROCESSOR_PATH)


def predict_price(area, bedrooms, bathrooms, stories,
                  mainroad, guestroom, basement, hotwaterheating,
                  airconditioning, parking, prefarea, furnishingstatus):
    """Return float predicted price from raw house features."""
    _load()
    data = pd.DataFrame({
        'area':             [float(area)],
        'bedrooms':         [int(bedrooms)],
        'bathrooms':        [int(bathrooms)],
        'stories':          [int(stories)],
        'mainroad':         [mainroad],
        'guestroom':        [guestroom],
        'basement':         [basement],
        'hotwaterheating':  [hotwaterheating],
        'airconditioning':  [airconditioning],
        'parking':          [int(parking)],
        'prefarea':         [prefarea],
        'furnishingstatus': [furnishingstatus],
    })
    processed = _preprocessor.transform(data)
    return float(_model.predict(processed)[0])
