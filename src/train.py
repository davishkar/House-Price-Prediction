from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import os
from data_loader import load_data, split_data
from preprocess import Preprocessor

def train_model(X_train, y_train):
    """Trains a Linear Regression model."""
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model

def evaluate_model(model, X_test, y_test):
    """Evaluates the model on test data and prints metrics."""
    predictions = model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    
    print(f"Model Evaluation:")
    print(f"Mean Squared Error (MSE): {mse:.2f}")
    print(f"Mean Absolute Error (MAE): {mae:.2f}")
    print(f"R-squared (R2): {r2:.2f}")
    return mse, mae, r2

def save_artifact(artifact, file_path):
    """Saves a python object (model or preprocessor) to disk."""
    joblib.dump(artifact, file_path)
    print(f"Saved artifact to {file_path}")

if __name__ == '__main__':
    data_path = os.path.join('data', 'raw', 'Housing.csv')
    print("Loading data...")
    df = load_data(data_path)
    
    print("Splitting data...")
    X_train_raw, X_test_raw, y_train, y_test = split_data(df, target_column='price')
    
    print("Preprocessing data...")
    preprocessor = Preprocessor()
    X_train = preprocessor.fit_transform(X_train_raw)
    X_test = preprocessor.transform(X_test_raw)
    
    print("Training model...")
    model = train_model(X_train, y_train)
    
    print("Evaluating model...")
    evaluate_model(model, X_test, y_test)
    
    print("Saving models...")
    save_artifact(model, 'model.joblib')
    save_artifact(preprocessor, 'preprocessor.joblib')
