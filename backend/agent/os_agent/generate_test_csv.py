import csv
import random
from datetime import datetime, timedelta

def generate_complex_csv(filename, num_rows):
    headers = [
        'TransactionID', 'Date', 'TimeOfDay', 'TotalBill', 'TipAmount', 
        'TipPercentage', 'Gender', 'Smoker', 'PartySize', 'PaymentMethod', 'FeedbackScore'
    ]
    data = []
    start_date = datetime(2023, 1, 1)

    for i in range(1, num_rows + 1):
        date = start_date + timedelta(days=random.randint(0, 365))
        time = random.choice(['Lunch', 'Dinner'])
        bill = round(random.uniform(10.0, 150.0), 2)
        tip_pct = random.uniform(0.10, 0.25)
        tip = round(bill * tip_pct, 2)
        
        row = [
            f"TXN-{i:04d}",
            date.strftime('%Y-%m-%d'),
            time,
            bill,
            tip,
            round(tip_pct * 100, 1),
            random.choice(['Male', 'Female']),
            random.choice(['Yes', 'No']),
            random.randint(1, 8),
            random.choice(['Credit Card', 'Cash', 'Mobile App', 'Gift Card']),
            random.randint(1, 5)
        ]
        data.append(row)

    with open(filename, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(data)

if __name__ == '__main__':
    generate_complex_csv('test.csv', 100)
