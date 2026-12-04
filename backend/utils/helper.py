# utils/helpers.py

def calculate_percentage_change(old_price, new_price):

    return round(((new_price - old_price) / old_price) * 100, 2)