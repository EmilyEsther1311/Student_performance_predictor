import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, KFold, cross_validate
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

from functools import lru_cache

def csv_to_df(path: str):
    #Read data from csv in to pandas dataframe
    return pd.read_csv(path)

def format_data(data):
    #Mapping all data to integer values
    data["sex"] = data["sex"].map({"F": 0, "M": 1})
    data["year_group_10"] = (data["year_group"] == 10).astype(int)
    data["year_group_11"] = (data["year_group"] == 11).astype(int)
    data["set_frac"] = data["class_set"] / data["total_sets"]
    data = data.drop(["id", "year_group", "class_set", "total_sets"], axis=1)
    data["exam_type"] = data["exam_type"].map({"F": 0, "H": 1})
    return data

def save_data(data):
    data.to_csv("formatted_student_data.csv", index=False)

def split_data_features_label(data, label: str):
    # Split data into features and label
    X = np.array(data.drop([label], axis=1))
    y = np.array(data[label])
    return X, y

def split_data_test_train(X, y, test_frac, seed):
    X_train, X_test, y_train, y_test = train_test_split(X,y, test_size=test_frac, shuffle=True, random_state=seed)
    return X_train, X_test, y_train, y_test

def fit_model(X, y):
    #Instantiating LinearRegression object
    reg = LinearRegression()
    #Fitting reg using training data
    reg.fit(X, y)
    return reg

@lru_cache(maxsize=1)
def generate_reg_model(path):
    print("Generating regression model...")
    data = csv_to_df(path)
    data = format_data(data)
    X, y = split_data_features_label(data, "grade3")
    reg = fit_model(X, y)
    return reg

def test_model(reg, X_test, y_test):
    y_pred = reg.predict(X_test)
    print("Fitted model errors:")
    print(f"   R^2: {r2_score(y_test, y_pred):.3f}")
    print(f"   MAE: {mean_absolute_error(y_test, y_pred):.3f}")
    print(f"   RMSE: {root_mean_squared_error(y_test, y_pred):.3f}")
    print()
    return y_pred

'''
- Divide data into 'folds' number of folds
- Train the model 'folds' times, each time using ('folds' - 1) folds for training and the 
  remaining fold for validation
'''

def cross_validate_model(reg,X,y,folds):
    cv = KFold(n_splits=folds, shuffle=True,random_state=42)
    scoring = {"r2": "r2", "mae":"neg_mean_absolute_error", "rmse":"neg_root_mean_squared_error"}

    results = cross_validate(reg, X, y, cv = cv, scoring=scoring)

    print("Cross validation errors:")
    print(f"   Mean R^2: {results["test_r2"].mean():.3f}")
    print(f"   Mean MAE: {-results["test_mae"].mean():.3f}")
    print(f"   Mean RMSE: {-results["test_rmse"].mean():.3f}")
    print()

def visualise_preds(y_test, y_pred):
    plt.figure(figsize=(8,6))

    plt.scatter(y_test, y_pred)
    plt.plot(y_test, y_test, color='green', label='Actual grade')
    plt.xlabel("Actual final grade")
    plt.ylabel("Predicted final grade")
    plt.title("Precited vs Actual grade")
    plt.legend()

    plt.show()

def gen_feature_corr_mat(data):
    corrs = data.corr(numeric_only=True)

    print("Feature correlation with 'grade3':")
    print(corrs["grade3"].sort_values(ascending=False))
    print()

    plt.figure(figsize = (16, 14))

    sns.heatmap(corrs, annot=True, cmap="coolwarm", center=0)

    plt.title("Feature Correlation Matrix")
    plt.show()

if __name__ == "__main__":
    data = csv_to_df("student_data.csv")
    data = format_data(data)

    #View correlation between features
    gen_feature_corr_mat(data)

    X, y = split_data_features_label(data, "grade3")
    X_train, X_test, y_train, y_test = split_data_test_train(X,y, 0.2, 42)
    cross_validate_model(LinearRegression(), X_train, y_train, 5)
    reg = fit_model(X_train, y_train)
    y_pred = test_model(reg, X_test, y_test)
    visualise_preds(y_test, y_pred)