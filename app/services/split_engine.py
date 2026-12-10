from decimal import Decimal, ROUND_HALF_UP


MONEY = Decimal("0.01")
ZERO = Decimal("0.00")


def money(value):
    return Decimal(str(value)).quantize(
        MONEY,
        rounding=ROUND_HALF_UP,
    )


def calculate_salary_split(salary_amount, rules):
    salary = money(salary_amount)

    if salary <= ZERO:
        raise ValueError("Salary must be greater than zero.")

    active_rules = sorted(
        [rule for rule in rules if rule.is_active],
        key=lambda rule: (rule.priority, str(rule.id)),
    )

    percentage_total = ZERO
    fixed_total = ZERO

    for rule in active_rules:
        if rule.rule_type == "fixed":
            amount = money(rule.amount)
            if amount <= ZERO:
                raise ValueError("Fixed allocation must be positive.")
            fixed_total += amount

        elif rule.rule_type == "percentage":
            percentage = Decimal(str(rule.percentage))
            if percentage <= ZERO or percentage > Decimal("100"):
                raise ValueError("Invalid allocation percentage.")
            percentage_total += percentage

        else:
            raise ValueError("Unsupported split rule type.")

    if percentage_total > Decimal("100"):
        raise ValueError("Total percentage allocations cannot exceed 100%.")

    allocations = []

    for rule in active_rules:
        if rule.rule_type == "fixed":
            amount = money(rule.amount)
        else:
            amount = money(
                salary * Decimal(str(rule.percentage))
                / Decimal("100")
            )

        allocations.append({
            "rule_id": str(rule.id),
            "beneficiary_id": (
                str(rule.beneficiary_id)
                if rule.beneficiary_id else None
            ),
            "destination": rule.destination,
            "rule_type": rule.rule_type,
            "amount": amount,
            "priority": rule.priority,
        })

    allocated_total = sum(
        (item["amount"] for item in allocations),
        ZERO,
    )

    if allocated_total > salary:
        raise ValueError(
            "Your split rules allocate more than your incoming salary."
        )

    remaining = money(salary - allocated_total)

    return {
        "salary": salary,
        "total_allocated": allocated_total,
        "remaining_balance": remaining,
        "allocations": allocations,
    }
