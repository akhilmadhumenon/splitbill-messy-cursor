from decimal import Decimal


def _paise(value):
    amount = Decimal(str(value)).quantize(Decimal("0.01"))
    return int(amount * 100)


def _shares(total_paise, count):
    # Whole rupees. Each leftover ₹1 goes to the next earlier name.
    rupees, spare_paise = divmod(total_paise, 100)
    base, extra = divmod(rupees, count)
    shares = []
    for index in range(count):
        person = (base + (1 if index < extra else 0)) * 100
        if index == 0:
            person += spare_paise
        shares.append(person)
    return shares


def _money(paise):
    rupees, cents = divmod(paise, 100)
    return f"{rupees}.{cents:02d}"


def balances_for(expenses, members):
    balances = {member: 0 for member in members}
    for expense in expenses:
        participants = expense["participants"] or list(members)
        if len(participants) == 0:
            raise ValueError("participants")
        total = _paise(expense["amount"])
        if expense["payer"] not in balances:
            raise ValueError("payer")
        balances[expense["payer"]] += total
        for person, share in zip(participants, _shares(total, len(participants))):
            if person not in balances:
                raise ValueError("participant")
            balances[person] -= share
    return balances


def _sides(balances, members):
    debtors = []
    creditors = []
    for name in members:
        balance = balances[name]
        if balance < 0:
            debtors.append((-balance, name))
        elif balance > 0:
            creditors.append((balance, name))
    return debtors, creditors


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors, creditors = _sides(balances, members)
    transfers = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        owed, debtor = debtors[i]
        due, creditor = creditors[j]
        paid = owed if owed < due else due
        transfers.append({"from": debtor, "to": creditor, "amount": _money(paid)})
        debtors[i] = (owed - paid, debtor)
        creditors[j] = (due - paid, creditor)
        if owed == paid:
            i += 1
        if due == paid:
            j += 1
    return transfers
