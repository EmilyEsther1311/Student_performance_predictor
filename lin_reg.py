import pandas as pd
import numpy as np
from sklearn import linear_model

#Read data from csv in to pandas dataframe
data = pd.read_csv("student_data.csv")

data = data[["gender","year_group","class_set","exam_type","attendance","class_size","quiz_average","grade1","grade2","grade3"]]

#Mapping all data to integer values
data["gender"] = data["gender"].map({"F": 0, "M": 1})
data = pd.get_dummies(data, columns=["year_group"], drop_first = True, dtype = int)
data["exam_type"] = data["exam_type"].map({"F": 0, "H": 1})

#Declare label
predict = "grade3"

# Split data into features and label
X = np.array(data.drop([predict], axis=1))
y = np.array(data[predict])

#Instantiating LinearRegression object
reg = linear_model.LinearRegression()

#Fitting reg using training data
reg.fit(X, y)

print(f"R^2: {reg.score(X,y)}")
print(f"Coefficients: {reg.coef_}")
print(f"Intercept: {reg.intercept_}")