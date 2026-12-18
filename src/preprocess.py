import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, OneHotEncoder

class Preprocessor:
    def __init__(self):
        self.numeric_features = ['area', 'bedrooms', 'bathrooms', 'stories', 'parking']
        self.binary_features = ['mainroad', 'guestroom', 'basement', 'hotwaterheating', 'airconditioning', 'prefarea']
        self.multi_features = ['furnishingstatus']
        
        self.preprocessor = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), self.numeric_features),
                ('bin', OrdinalEncoder(categories=[['no', 'yes']] * len(self.binary_features)), self.binary_features),
                ('cat', OneHotEncoder(drop='first', sparse_output=False), self.multi_features)
            ])
        self.is_fitted = False

    def fit_transform(self, X):
        """Fits the preprocessor to the data and transforms it."""
        X_transformed = self.preprocessor.fit_transform(X)
        self.is_fitted = True
        
        # Get feature names after transformation for DataFrame
        num_names = self.numeric_features
        bin_names = self.binary_features
        cat_names = list(self.preprocessor.named_transformers_['cat'].get_feature_names_out(self.multi_features))
        self.feature_names = num_names + bin_names + cat_names
        
        return pd.DataFrame(X_transformed, columns=self.feature_names)

    def transform(self, X):
        """Transforms the data using the fitted preprocessor."""
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before calling transform.")
        X_transformed = self.preprocessor.transform(X)
        return pd.DataFrame(X_transformed, columns=self.feature_names)
