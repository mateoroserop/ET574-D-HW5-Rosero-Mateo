# Spambase Visualizer (ET574 HW5)

## Project Title and Description
A desktop application built with wxPython that loads the UCI **Spambase** dataset and shows Matplotlib visualizations in a pop-up window. It explores how spam emails differ from legitimate emails, a common cybersecurity problem (spam/phishing detection).

**Dataset:** Spambase, UCI Machine Learning Repository.

## Features
- Simple wxPython window with an **Open Spambase Dataset…** button (file dialog).
- Loads and validates the data with Pandas (checks column count and labels, drops bad rows); handles errors with message boxes.
- Dropdown to choose a plot, then **Show Plot**:
  - Scatter: `!` frequency vs `$` frequency, colored by spam / not spam
  - Bar: average frequency of selected words/characters by class
  - Histogram: average capital-letter run length (log scale, via NumPy bins)
- The plot opens in a Matplotlib pop-up window and is also saved as `HW5.png`.

## Technologies Used
Python 3, NumPy, Pandas, Matplotlib, wxPython

## Installation Instructions
1. Install Python 3.9+.
2. (Optional) create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Download `spambase.data` from the dataset page below and place it in this folder (or anywhere you like).

> wxPython GUIs must be run on a local machine (not GitHub Codespaces).

## How to Run the Application
```
python main.py
```
Click **Open Spambase Dataset…**, select `spambase.data`, then pick a plot type and click **Show Plot**.

## Dataset Information
- Link: https://archive.ics.uci.edu/dataset/94/spambase
- 4,601 emails, 57 numeric features plus a label (1 = spam, 0 = not spam).
- Features are word and character frequencies (e.g. "free", "money", `!`, `$`) and capital-letter run-length statistics.

## Project Structure
```
HW5/
├── main.py
├── SpambaseVisualizerApp.py
├── spambase.data
├── requirements.txt
├── README.md
└── HW5.png
```
