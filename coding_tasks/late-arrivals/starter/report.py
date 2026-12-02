def daily_totals(rows):
    totals = {}
    for row in rows:
        day = row["day"]
        totals[day] = totals.get(day, 0) + row["amount"]
    return totals
