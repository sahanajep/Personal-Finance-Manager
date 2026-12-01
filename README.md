# Personal Finance Manager

A personal finance management application built with Python, Streamlit, SQLite, Pandas, and Plotly. The application helps users track expenses, manage monthly budgets, monitor outstanding debt, and visualize spending habits through an interactive dashboard.

## Live Demo

- **Application:** https://personal-finance-manager-n85r6xib3xylhqfpoxnxi3.streamlit.app/
- **Source Code:** https://github.com/sahanajep/Personal-Finance-Manager/tree/main
## Video Demonstration:

## Screenshots

### Spending Dashboard
Visualizes spending by category and month, with interactive filters, financial summaries, and CSV export functionality.

<img width="1441" height="811" alt="PFM1" src="https://github.com/user-attachments/assets/dcdf97db-fbe1-4cba-a52d-6cd521c71231" />


### Transaction Management
Allows users to add, edit, delete, and categorize expenses while maintaining a record of their transactions.

<img width="1441" height="811" alt="PFM2" src="https://github.com/user-attachments/assets/737dd02d-5b31-4093-add3-c6720baf9b73" />


### Monthly Budget Planner
Tracks monthly income, expenses, remaining budget, and debt payments. Provides visual indicators and alerts based on budget usage.

<img width="1441" height="811" alt="PFM3" src="https://github.com/user-attachments/assets/ee8dc0d2-cd51-4ddc-baba-f8533b06ba60" />


### Debt Manager
Allows users to track outstanding debt, record payments, and monitor remaining balances.

<img width="1441" height="811" alt="PFM4" src="https://github.com/user-attachments/assets/c14f37e8-b4d4-48f5-adc7-f37069f6f089" />


## Key Features

- Add, edit, delete, and categorize expenses
- Interactive spending visualizations
- Filter transactions by category and date
- Export filtered transaction data as a CSV file
- Set monthly income and spending budgets
- Monitor budget progress and receive spending alerts
- Track outstanding debt and record payments
- Store financial records using SQLite

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application logic and financial calculations |
| Streamlit | Interactive web interface |
| SQLite | Database management and persistent storage |
| Pandas | Data processing and analysis |
| Plotly | Interactive charts and visualizations |

## Project Structure

```
Personal-Finance-Manager/
├── app.py
├── database.py
├── requirements.txt
└── .gitignore
```

- `app.py` manages the user interface, financial calculations, and data visualizations.
- `database.py` handles database initialization, transaction management, financial settings, and debt tracking.
- `requirements.txt` contains the application dependencies.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sahanajep/Personal-Finance-Manager.git
cd Personal-Finance-Manager
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
streamlit run app.py
```

## Future Improvements

- User authentication and individual accounts
- Recurring expense tracking
- Savings goals and progress tracking
- Cloud-based database integration
- Advanced financial analytics

## Author

Sahana Phillips

Computer Science Student | University of Ottawa

[LinkedIn](https://www.linkedin.com/in/sahana-phillips-7a7459325/)
