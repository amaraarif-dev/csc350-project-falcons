"""
CSC350 Programming for AI - Semester Project
Project: CarValue Pakistan (PakWheels used cars)

Run this file from the project folder:
    python analysis.py

It will:
    1. load data/raw.csv
    2. clean it and save data/clean.csv
    3. answer 5 questions and save 5 charts in charts/
"""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------
# Paths (relative to this file, so it works on any computer)
# ---------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "raw.csv"
CLEAN_PATH = BASE_DIR / "data" / "clean.csv"
CHART_DIR = BASE_DIR / "charts"

# The data was scraped in 2022 (newest car year is 2022),
# so we calculate car age from 2022.
REFERENCE_YEAR = 2022

# 1 lakh = 100,000 rupees. Prices in lakh are easier to read.
LAKH = 100_000


class DataAnalyzer:
    """Loads, cleans and analyses the PakWheels used cars data."""

    def __init__(self, raw_path=RAW_PATH, clean_path=CLEAN_PATH):
        self.raw_path = raw_path
        self.clean_path = clean_path
        self.df = None
        CHART_DIR.mkdir(exist_ok=True)  # make charts/ folder if missing

    # -----------------------------------------------------------
    # Step 1: load and explore
    # -----------------------------------------------------------
    def load(self):
        """Read the raw CSV and print a first look at it."""
        self.df = pd.read_csv(self.raw_path)
        print("=== LOAD AND EXPLORE ===")
        print("Shape (rows, columns):", self.df.shape)
        print(self.df.head())
        print()
        self.df.info()
        print()
        print(self.df.describe())
        print()
        print("Missing values per column:")
        print(self.df.isna().sum())
        print()

    # -----------------------------------------------------------
    # Step 2: clean
    # -----------------------------------------------------------
    def clean(self):
        """Fix duplicates, text, missing values and wrong numbers."""
        print("=== CLEANING ===")
        rows_start = len(self.df)

        # 1) Duplicates: same row twice would be counted twice
        dups = self.df.duplicated().sum()
        self.df = self.df.drop_duplicates()
        print("Duplicate rows removed:", dups)

        # 2) Text fixes: remove extra spaces, same capital letters
        text_cols = ["city", "assembly", "body", "make", "model",
                     "transmission", "fuel", "color", "registered"]
        for col in text_cols:
            self.df[col] = self.df[col].str.strip().str.title()

        # 3) Missing values in important columns: drop the row.
        #    Without price, year or engine the car cannot be analysed,
        #    and only a few thousand rows are affected.
        before = len(self.df)
        self.df = self.df.dropna(subset=["price", "year", "engine"])
        print("Rows dropped (missing price/year/engine):", before - len(self.df))

        # 4) Missing values in category columns: fill with "Unknown"
        #    (dropping them would lose too many rows, e.g. assembly)
        for col in ["assembly", "body", "fuel", "color"]:
            n_missing = self.df[col].isna().sum()
            self.df[col] = self.df[col].fillna("Unknown")
            print(f"Filled {n_missing} missing values in '{col}' with Unknown")

        # 5) Wrong numbers (outliers). Some prices are far too high
        #    (up to 52 crore) or mileage is impossible.
        before = len(self.df)
        self.df = self.df[(self.df["price"] >= 100_000)
                          & (self.df["price"] <= 100_000_000)]
        self.df = self.df[self.df["mileage"] <= 500_000]
        print("Rows dropped (price outside 1 lakh - 10 crore, mileage > 500,000):",
              before - len(self.df))

        # 6) Fix types: year should be a whole number
        self.df["year"] = self.df["year"].astype(int)

        # 7) New columns we need for the questions
        self.df["car_age"] = REFERENCE_YEAR - self.df["year"]
        self.df["price_lakh"] = self.df["price"] / LAKH

        # Save the clean data
        self.df.to_csv(self.clean_path, index=False)
        print(f"Rows before: {rows_start}, rows after: {len(self.df)}")
        print("Saved:", self.clean_path)
        print()

    # -----------------------------------------------------------
    # Small helper to save every chart the same way
    # -----------------------------------------------------------
    def _save_chart(self, filename):
        plt.tight_layout()
        plt.savefig(CHART_DIR / filename, dpi=150)
        plt.close()
        print("Chart saved: charts/" + filename)

    # -----------------------------------------------------------
    # Q1: Which city has the highest average price? Still highest
    #     for cars under 5 years old?   (bar chart)
    # -----------------------------------------------------------
    def answer_q1(self):
        print("=== Q1: Highest average price by city ===")
        df = self.df
        top_cities = df["city"].value_counts().head(8).index  # 8 biggest cities
        df = df[df["city"].isin(top_cities)]

        all_cars = df.groupby("city")["price_lakh"].mean()
        young = df[df["car_age"] < 5].groupby("city")["price_lakh"].mean()
        table = pd.DataFrame({"All cars": all_cars, "Under 5 years": young})
        table = table.sort_values("All cars", ascending=False).round(1)
        print(table)

        table.plot(kind="bar", figsize=(9, 5), color=["#1f9e6e", "#0b4f33"])
        plt.title("Average car price by city (top 8 cities)")
        plt.xlabel("City")
        plt.ylabel("Average price (lakh Rs)")
        plt.xticks(rotation=30)
        self._save_chart("q1_city_prices.png")

        best_all = table["All cars"].idxmax()
        best_young = table["Under 5 years"].idxmax()
        print(f"ANSWER: {best_all} has the highest average price for all cars; "
              f"for cars under 5 years the highest is {best_young}.\n")

    # -----------------------------------------------------------
    # Q2: Which make keeps its value best as the car gets older?
    #     (line chart)
    # -----------------------------------------------------------
    def answer_q2(self):
        print("=== Q2: Price by car age for top 4 makes ===")
        top_makes = self.df["make"].value_counts().head(4).index
        df = self.df[self.df["make"].isin(top_makes) & (self.df["car_age"] <= 15)]

        by_age = df.groupby(["car_age", "make"])["price_lakh"].mean().unstack()
        print(by_age.round(1))

        by_age.plot(kind="line", marker="o", figsize=(9, 5))
        plt.title("How average price falls as cars get older")
        plt.xlabel("Car age (years)")
        plt.ylabel("Average price (lakh Rs)")
        plt.legend(title="Make")
        plt.grid(alpha=0.3)
        self._save_chart("q2_price_vs_age.png")

        # How much of the price is left at age 10 compared to age 1?
        kept = (by_age.loc[10] / by_age.loc[1] * 100).round(0)
        best = kept.idxmax()
        print("Price kept at age 10 compared to age 1 (%):")
        print(kept)
        print(f"ANSWER: {best} keeps the most value (about {kept[best]:.0f}% "
              f"of its age-1 price at age 10).\n")

    # -----------------------------------------------------------
    # Q3: Do cars with more mileage cost less?  (scatter plot)
    #     We compare only cars of age 3-5, so age does not
    #     hide the effect of mileage.
    # -----------------------------------------------------------
    def answer_q3(self):
        print("=== Q3: Mileage vs price ===")
        df = self.df
        corr_all = df["mileage"].corr(df["price_lakh"], method="spearman")

        same_age = df[(df["car_age"] >= 3) & (df["car_age"] <= 5)]
        same_age = same_age[(same_age["mileage"] <= 300_000)
                            & (same_age["price_lakh"] <= 100)]
        corr_same = same_age["mileage"].corr(same_age["price_lakh"],
                                             method="spearman")
        print("Correlation, all cars:", round(corr_all, 2))
        print("Correlation, cars aged 3-5 only:", round(corr_same, 2))

        sample = same_age.sample(min(3000, len(same_age)), random_state=1)
        plt.figure(figsize=(9, 5))
        plt.scatter(sample["mileage"], sample["price_lakh"], s=8, alpha=0.4)
        plt.title("Mileage vs price (cars aged 3-5 years)")
        plt.xlabel("Mileage (km)")
        plt.ylabel("Price (lakh Rs)")
        self._save_chart("q3_mileage_vs_price.png")

        if abs(corr_same) < 0.1:
            print(f"ANSWER: Across all cars higher mileage goes with lower price "
                  f"(correlation {corr_all:.2f}), but this is mostly because "
                  f"older cars have more mileage. For cars of the same age the "
                  f"link almost disappears ({corr_same:.2f}).\n")
        else:
            print(f"ANSWER: Higher mileage goes with lower price: correlation is "
                  f"{corr_all:.2f} for all cars and {corr_same:.2f} for cars of "
                  f"the same age group.\n")

    # -----------------------------------------------------------
    # Q4: How much more do automatic cars cost than manual cars,
    #     in each age group?  (grouped bar chart)
    # -----------------------------------------------------------
    def answer_q4(self):
        print("=== Q4: Automatic vs manual ===")
        df = self.df.copy()
        df["age_group"] = pd.cut(df["car_age"], bins=[-1, 4, 9, 14],
                                 labels=["0-4 years", "5-9 years", "10-14 years"])
        table = (df.groupby(["age_group", "transmission"], observed=True)
                   ["price_lakh"].median().unstack().round(1))
        print(table)

        table.plot(kind="bar", figsize=(8, 5), color=["#0b4f33", "#1f9e6e"])
        plt.title("Median price: automatic vs manual")
        plt.xlabel("Car age group")
        plt.ylabel("Median price (lakh Rs)")
        plt.xticks(rotation=0)
        self._save_chart("q4_automatic_vs_manual.png")

        diff = ((table["Automatic"] / table["Manual"] - 1) * 100).round(0)
        print("Automatic costs more than manual by (%):")
        print(diff)
        print(f"ANSWER: Automatic cars are {diff.min():.0f}% to "
              f"{diff.max():.0f}% more expensive than manual cars "
              f"depending on the age group.\n")

    # -----------------------------------------------------------
    # Q5: Is the average price higher than the typical (median)
    #     price?  (histogram)
    # -----------------------------------------------------------
    def answer_q5(self):
        print("=== Q5: Price distribution ===")
        prices = self.df["price_lakh"]
        mean_price = prices.mean()
        median_price = prices.median()
        print("Mean price (lakh):", round(mean_price, 1))
        print("Median price (lakh):", round(median_price, 1))

        plt.figure(figsize=(9, 5))
        plt.hist(prices[prices <= 100], bins=50, color="#1f9e6e")
        plt.axvline(mean_price, color="red", linestyle="--",
                    label=f"Mean = {mean_price:.1f}")
        plt.axvline(median_price, color="black", linestyle="--",
                    label=f"Median = {median_price:.1f}")
        plt.title("How car prices are spread (cars up to 1 crore)")
        plt.xlabel("Price (lakh Rs)")
        plt.ylabel("Number of cars")
        plt.legend()
        self._save_chart("q5_price_distribution.png")

        gap = (mean_price / median_price - 1) * 100
        print(f"ANSWER: Yes. The mean ({mean_price:.1f} lakh) is {gap:.0f}% "
              f"higher than the median ({median_price:.1f} lakh) because a few "
              f"expensive cars pull the average up.\n")

    # -----------------------------------------------------------
    # Run everything from top to bottom
    # -----------------------------------------------------------
    def run_all(self):
        self.load()
        self.clean()
        self.answer_q1()
        self.answer_q2()
        self.answer_q3()
        self.answer_q4()
        self.answer_q5()
        print("All done. Check the charts/ folder and data/clean.csv")


if __name__ == "__main__":
    analyzer = DataAnalyzer()
    analyzer.run_all()
