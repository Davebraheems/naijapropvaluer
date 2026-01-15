import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
import joblib
import os
os.makedirs('backend', exist_ok=True)


# Load the dataset
df = pd.read_csv('data/nigeria_properties.csv')

# Optional: clean column names
df.columns = df.columns.str.strip()

# Define features and target
X = df.drop('price', axis=1)
y = df['price']

# Categorical and numerical columns based on your dataset
categorical_features = ['title', 'town', 'state']
numerical_features = ['bedrooms', 'bathrooms', 'toilets', 'parking_space']

# Column transformer
preprocessor = ColumnTransformer([
    ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
], remainder='passthrough')  # passthrough numerical columns

# Pipeline: preprocessing + model
model = Pipeline([
    ('preprocessor', preprocessor),
    ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
])

# Split data (train/test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Fit the model
model.fit(X_train, y_train)

# Evaluate the model
y_pred = model.predict(X_test)
print("R² Score:", r2_score(y_test, y_pred))

# Save the model
joblib.dump(model, 'backend/model.pkl')
print("✅ Model saved to backend/model.pkl")

