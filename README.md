# CarValue Pakistan: PakWheels Used Car Analysis

CSC350 Programming for AI | Semester Project | Fall 2026

## 1. Group members
| Name | Roll number |
|------|-------------|
| Member 1 Amara Arif| 24-UON-0328 |
| Member 2 | Amina Azam | 24-UON-0372 |
| Member 3 | Maria Ishfaq | 24-UON-0346 |

## 2. Dataset
- Name: PakWheels used car data (v02)
- Link: ((https://www.kaggle.com/datasets/talhabarkaatahmad/pakistan-used-car-prices-2023/code))
- Rows: 77,878 (72,248 after cleaning)
- Columns: 14 (city, make, model, year, engine, transmission, fuel, color, mileage, price, ...)
- One row = one used car advertisement on PakWheels.

## 3. Our 5 questions
1. Which city has the highest average car price, and is it still highest for cars under 5 years old?
2. Which make (Toyota, Honda, Suzuki, Daihatsu) keeps its value best as the car gets older?
3. Do cars with more mileage cost less, even when we compare cars of the same age?
4. How much more expensive are automatic cars than manual cars in each age group?
5. Is the average price higher than the typical (median) price?

## 4. Findings (one sentence each)
1. ANSWER: Islamabad has the highest average price for all cars; for cars under 5 years the highest is Islamabad.
2. ANSWER: Toyota keeps the most value (about 61% of its age-1 price at age 10).
3. ANSWER: Across all cars higher mileage goes with lower price (correlation -0.29), but this is mostly because older cars have more mileage. For cars of the same age the link almost disappears (-0.01).
4. ANSWER: Automatic cars are 85% to 110% more expensive than manual cars depending on the age group.
5. ANSWER: Yes. The mean (37.8 lakh) is 40% higher than the median (27.0 lakh) because a few expensive cars pull the average up.

Limit of our data: these are asking prices in ads, not final sale prices, and
different models of the same make are mixed together.

## 5. How to run
```
pip install pandas matplotlib scipy
python analysis.py
```
The program reads `data/raw.csv`, saves `data/clean.csv`, and saves 5 charts in `charts/`.

## 6. Who did what
- Member 1: cleaning (`load`, `clean`), GitHub repo
- Member 2: Q1, Q2, Q3 and their charts
- Member 3: Q4, Q5, README, slides
