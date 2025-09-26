import pandas as pd
input_path="C:/Users/hemalatha/Desktop/attest-eda/data/standardized_logs.csv" 
df=pd.read_csv(input_path)
print("Original Shape:", df.shape)
print(" Missing values per column:")
print(df.isnull().sum())
df=df.dropna(subset=["test_case_id", "status"])
df["status"]=df["status"].astype(str).str.strip().str.lower().map({
    "pass": "Pass",
    "fail":"Fail",
    "abort":"Abort"})
df=df[df["status"].isin(["Pass", "Fail", "Abort"])]
if "timestamp" in df.columns:
    df["timestamp"]=pd.to_datetime(df["timestamp"],errors="coerce")
df=df.dropna(subset=["timestamp"])
output_path="C:/Users/hemalatha/Desktop/attest-eda/data/preprocessed_logs.csv"
df.to_csv(output_path,index=False)
print("Preprocessed logs saved to:",output_path)
print("Clean Data Shape:",df.shape)
print(df.head())

