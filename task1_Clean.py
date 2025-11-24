import os
import pandas as pd
import matplotlib.pyplot as plt

input_file = "Sample - Superstore.csv"
output_file = "Cleaned-Sample-SuperStore.csv"
os.makedirs(output_file, exist_ok=True)

clean_path = os.path.join(output_file, "superstore-cleaned.csv")
summary_path = os.path.join(output_file, "task1_insights.txt")
readme_path = os.path.join(output_file, "FUTURE_DS_01_README.md")
plot_monthly = os.path.join(output_file, "monthly_sales.png")
plot_category = os.path.join(output_file, "category_sales.png")

try:
    df = pd.read_csv(input_file, parse_dates=['Order Date', 'Ship Date'])
except Exception:
    df = pd.read_csv(input_file , encoding='latin1' , parse_dates = ['Order Date', 'Ship Date'])

# Data Cleaning
df.columns = [col.strip().replace(' ','_').lower() for col in df.columns]
rename_map = {col: col.lower().replace(' ','_').replace('-','_').replace('/','_')for col in df.columns}
df.rename(columns=rename_map, inplace=True)

# Ensure Numerics and Dates
for col in ("sales", "profit", "quantity", "discount"):
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

for col in ("order_date", "ship_date"):
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# Remove Duplicates and Handle Missing Values
df.drop_duplicates(inplace=True)
essentails = [col for col in("order_id", "order_date", "product_name") if col in df.columns]
df.dropna(subset=essentails)
for col in ("sales", "profit", "quantity", "discount"):
    if col in df.columns:
        df[col].fillna(0)

# Derived Fields
if "order_date" in df.columns:
    df['order_year'] = df['order_date'].dt.year
    df['order_month'] = df['order_date'].dt.to_period('M').astype(str)
    df['order_day'] = df['order_date'].dt.day

if "sales" in df.columns and "profit" in df.columns:
    df['profit_margin'] = df.apply(lambda row: (row["profit"]/row["sales"]) if row["sales"]!= 0 else 0.0, axis=1)

# Save Cleaned Data
df.to_csv(clean_path, index=False)
print(f"Cleaned data saved to {clean_path}")


# Exploratory Data Analysis (EDA)
total_sales = df["sales"].sum() if "sales" in df.columns else None
total_profit = df["profit"].sum() if "profit" in df.columns else None
n_orders = df["order_id"].nunique() if "order_id" in df.columns else None
n_products = df["product_name"].nunique() if "product_name" in df.columns else None
date_range = (df["order_date"].min(), df["order_date"].max()) if "order_date" in df.columns else (None, None)

top_products = df.groupby("product_name")["sales"].sum().sort_values(ascending=False).head(10)
top_categories = df.groupby("category")["sales"].sum().sort_values(ascending=False).head(10)

with open(summary_path, "w") as f:
    f.write("Task 1 — Superstore E-commerce Dataset (cleaned)\n\n")
    f.write(f"Rows after cleaning: {len(df)}\n\n")
    f.write(f"Total Sales: {total_sales}\n")
    f.write(f"Total Profit: {total_profit}\n")
    f.write(f"Number of Orders: {n_orders}\n")
    f.write(f"Number of Unique Products: {n_products}\n")
    f.write(f"Date Range: {date_range[0]} to {date_range[1]}\n\n")
    f.write("Top 10 Products by Sales:\n")
    for prod, val in top_products.items():
        f.write(f"- {prod}: {val}\n")
    f.write("\nTop Categories by Sales:\n")
    for cat, val in top_categories.items():
        f.write(f"- {cat}: {val}\n")

print("Saved EDA summary to:", summary_path)


# Plots
if "order_month" in df.columns and "sales" in df.columns:
    monthly_sales = df.groupby("order_month")["sales"].sum().reset_index()
    monthly_sales = monthly_sales.sort_values("order_month")
    plt.figure(figsize=(10,4))
    plt.plot(monthly_sales["order_month"], monthly_sales["sales"], marker='o')
    plt.xlabel("Order Month")
    plt.ylabel("Sales")
    plt.title("Monthly Sales Trend")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(plot_monthly)
    plt.close()
    print("Saved monthly sales plot to:", plot_monthly)

if "category" in df.columns and "sales" in df.columns:
    cat_sales = df.groupby("category")["sales"].sum().sort_values(ascending=False).reset_index()
    plt.figure(figsize=(8,4))
    plt.bar(cat_sales["category"], cat_sales["sales"])
    plt.xlabel("Category")
    plt.ylabel("Sales")
    plt.title("Sales by Category")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(plot_category)
    plt.close()
    print("Saved category sales plot to:", plot_category)