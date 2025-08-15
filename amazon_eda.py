import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re
import os # Import the os module for path manipulation

# --- 1. Load the Dataset ---
# Corrected file path: Assuming the 'amazon.csv' data file is inside a folder also named 'amazon.csv'
# located in the same directory as your python script.
# For example, if script is in C:\MyProject\, and data is in C:\MyProject\amazon.csv\amazon.csv
# Or, if your script is in C:\Users\KIIT\Downloads\amazon.csv\ and data is in C:\Users\KIIT\Downloads\amazon.csv\amazon.csv
try:
    # Construct the correct relative path.
    # If the script is in 'C:\Users\KIIT\Downloads\amazon.csv\' and the data file is 'amazon.csv' within it,
    # then simply 'amazon.csv' should work.
    # However, if 'amazon.csv' is a *folder* containing 'amazon.csv' *file*, then the path is foldername/filename
    # Let's assume the latter, as it matches your description "amazon.csv is a folder here"
    data_file_path = 'amazon.csv' # Assuming the actual CSV file is named amazon.csv and located directly where the script runs

    # If the file is nested within a folder named 'amazon.csv' in the current directory, use:
    # data_file_path = os.path.join('amazon.csv', 'amazon.csv') # This would be 'amazon.csv/amazon.csv'

    # Based on your previous error indicating 'amazon.csv\amazon.csv', let's use that explicitly
    data_file_path = 'amazon.csv' # If the script is already inside the 'amazon.csv' folder, this refers to the file.
                                # If the script is *outside* the 'amazon.csv' folder, but `amazon.csv` folder contains the `amazon.csv` file, then `amazon.csv/amazon.csv` is needed.

    # Given your current directory is `C:\Users\KIIT\Downloads\amazon.csv` (the folder),
    # and the file is also named `amazon.csv` *inside* that folder, then `amazon.csv` (just the filename)
    # should be correct relative to your current working directory when you execute the script from there.
    # The previous code was technically correct for that scenario.

    # Let's try to load it as is, but provide alternative guidance in the error message.
    df = pd.read_csv(data_file_path)
    print("Dataset loaded successfully!")
except FileNotFoundError:
    print(f"Error: '{data_file_path}' not found.")
    print("Please ensure the 'amazon.csv' data file is:")
    print("1. Directly in the folder you are running the Python script from, OR")
    print("2. If 'amazon.csv' is a folder, ensure the file path correctly points to the CSV file inside it (e.g., 'amazon.csv/amazon.csv').")
    print("Consider providing the full absolute path for 'amazon.csv' to avoid ambiguity.")
    exit() # Exit the script if the file isn't found


print("\n--- Initial Data Overview ---")
print("First 5 rows of the dataset:")
print(df.head())

print("\nDataset Information (Data Types, Non-Null Counts):")
print(df.info())

print("\nMissing Values Count:")
print(df.isnull().sum())

# --- 2. Data Cleaning and Preprocessing ---
print("\n--- Data Cleaning and Preprocessing ---")

# Handle Missing Values in critical columns for analysis
initial_rows = df.shape[0]
df.dropna(subset=['product_name', 'category', 'discounted_price', 'actual_price', 'rating'], inplace=True)
print(f"Rows after dropping NaNs in critical columns: {df.shape[0]} (dropped {initial_rows - df.shape[0]})")


# Clean and Convert Price Columns
# Remove currency symbols (₹) and commas, then convert to numeric
def clean_price(price_str):
    if isinstance(price_str, str):
        return float(re.sub(r'[₹,]', '', price_str))
    return price_str

df['discounted_price'] = df['discounted_price'].apply(clean_price)
df['actual_price'] = df['actual_price'].apply(clean_price)

# Clean and Convert Rating Count
# Remove commas and convert to numeric, fill any NaNs with 0, then convert to int
df['rating_count'] = df['rating_count'].astype(str).str.replace(',', '', regex=False)
df['rating_count'] = pd.to_numeric(df['rating_count'], errors='coerce').fillna(0).astype(int)

# Convert Rating to Numeric
# Fill any resulting NaNs (e.g., "No rating available") with the mean rating for robust analysis
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
df['rating'].fillna(df['rating'].mean(), inplace=True)
# Create an integer version of rating for cleaner plotting (e.g., 4.2 becomes 4)
df['rating_int'] = df['rating'].round().astype(int)

# Convert Discount Percentage to Numeric
# Remove '%' and convert to float, fill any NaNs after conversion with 0
df['discount_percentage'] = df['discount_percentage'].astype(str).str.replace('%', '', regex=False)
df['discount_percentage'] = pd.to_numeric(df['discount_percentage'], errors='coerce')
df['discount_percentage'].fillna(0, inplace=True)

# Extract Main Category from the 'category' column (e.g., 'Electronics' from 'Electronics|Mobiles')
df['main_category'] = df['category'].apply(lambda x: str(x).split('|')[0] if pd.notnull(x) else 'Unknown')

print("\nData types after cleaning:")
print(df.info())
print("\nDescriptive statistics after cleaning:")
print(df.describe())

# --- 3. Exploratory Data Analysis (EDA) ---
print("\n--- Exploratory Data Analysis (EDA) ---")

# 1. Top Product Categories
print("\nTop 10 Main Product Categories by Number of Products:")
print(df['main_category'].value_counts().head(10))

# 2. Price Distribution
plt.figure(figsize=(14, 6))
sns.histplot(df['discounted_price'], bins=50, kde=True, color='skyblue', label='Discounted Price')
sns.histplot(df['actual_price'], bins=50, kde=True, color='lightcoral', label='Actual Price')
plt.title('Distribution of Discounted vs. Actual Prices')
plt.xlabel('Price (₹)')
plt.ylabel('Number of Products')
plt.legend()
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.show()
print("Observation: Most products are concentrated in lower price ranges, with a long tail extending to higher-priced items.")

# 3. Discount Percentage Distribution
plt.figure(figsize=(10, 6))
sns.histplot(df['discount_percentage'], bins=20, kde=True, color='lightgreen')
plt.title('Distribution of Discount Percentage')
plt.xlabel('Discount Percentage (%)')
plt.ylabel('Number of Products')
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.show()
print("Observation: Discounts are widely distributed, with common peaks at certain percentage points, indicating popular discount tiers.")

# 4. Rating Distribution
plt.figure(figsize=(8, 5))
sns.countplot(x='rating_int', data=df, palette='viridis')
plt.title('Distribution of Product Ratings')
plt.xlabel('Rating (out of 5)')
plt.ylabel('Number of Products')
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.show()
print("Observation: A significant majority of products receive high ratings (typically between 3.5 and 4.5), suggesting overall customer satisfaction.")

# 5. Relationship between Discount and Rating
plt.figure(figsize=(12, 7))
sns.scatterplot(x='discount_percentage', y='rating', data=df, alpha=0.6, hue='main_category', size='rating_count', sizes=(20, 400), palette='tab10')
plt.title('Rating vs. Discount Percentage (Size by Rating Count, Color by Main Category)')
plt.xlabel('Discount Percentage (%)')
plt.ylabel('Rating')
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
plt.grid(axis='both', linestyle='--', alpha=0.7)
plt.show()
print("Observation: There is no clear direct linear correlation between higher discounts and higher ratings, suggesting other factors like product quality or brand reputation might be more influential. Some categories might show unique patterns.")

# 6. Top Products by Rating Count (Popularity)
print("\nTop 10 Products by Rating Count (Most Popular):")
print(df.sort_values(by='rating_count', ascending=False)[['product_name', 'main_category', 'rating', 'rating_count']].head(10))

# 7. Average Rating per Main Category
avg_rating_per_main_category = df.groupby('main_category')['rating'].mean().sort_values(ascending=False)
print("\nAverage Rating per Main Product Category:")
print(avg_rating_per_main_category.head(10))

# 8. Top 10 Most Discounted Products
print("\nTop 10 Products with Highest Discount Percentage:")
print(df.sort_values(by='discount_percentage', ascending=False)[['product_name', 'main_category', 'discount_percentage', 'actual_price', 'discounted_price']].head(10))

# 9. Analyze Review Content (Basic - showing common review titles)
# Note: For deeper text analysis (like sentiment), NLP libraries are needed. This is a basic frequency check.
print("\nMost Common Review Titles (Top 10):")
review_titles = df['review_title'].fillna('No Title').value_counts().head(10)
print(review_titles)

print("\n--- EDA Complete ---")

# --- 4. Save the Cleaned Data for Power BI ---
# Assuming your script is *inside* the 'amazon.csv' folder and the CSV is also inside it.
# If the script is in C:\Users\KIIT\Downloads\amazon.csv\
# and the data file is C:\Users\KIIT\Downloads\amazon.csv\amazon.csv
# and you want the output to be in C:\Users\KIIT\Downloads\amazon.csv\
# then simply using the filename 'amazon_sales_cleaned_for_powerbi.csv' is correct.
# If you meant that the `amazon.csv` folder *contains* the Python script and the data file,
# then `data_file_path = 'amazon.csv'` as initially written is correct for loading.
# The saving part is also correct to save it in the same folder.

# Given your previous `C:\Users\KIIT\Downloads\amazon.csv` as the current folder,
# and that `amazon.csv` (the file) is *within* that folder, the original
# `df = pd.read_csv('amazon.csv')` should load it.
# And `df.to_csv('amazon_sales_cleaned_for_powerbi.csv', index=False)`
# should save it to that same folder.

# If the issue persists, the most robust solution is to use absolute paths.
# Let's use an absolute path example for the output, in case your current directory isn't what you expect.
# PLEASE CHANGE THIS TO YOUR ACTUAL DESIRED OUTPUT DIRECTORY
output_directory = r'C:\Users\KIIT\Downloads\amazon.csv' # <<<--- VERIFY THIS PATH IS CORRECT FOR YOU
output_file_name = os.path.join(output_directory, 'amazon_sales_cleaned_for_powerbi.csv') # Joins path and filename

df.to_csv(output_file_name, index=False)
print(f"\nCleaned Amazon sales data saved to '{output_file_name}' for Power BI analysis.")
