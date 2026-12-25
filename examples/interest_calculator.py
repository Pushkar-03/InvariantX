"""Synthetic Interest Calculator example for InvariantX v1.0.

Description:
Calculates simple and compound interest for savings and loan accounts.
Contains intentional precision, boundary, and validation issues for review.

Documented Business Rules:
1. Principal must be greater than 0.
2. Annual interest rate must be between 0% and 100% (0.0 to 1.0 inclusive).
3. Time period in years and compounding frequency must be positive integers/values.
4. Monetary outputs should be rounded half-even (banker's rounding) to 2 decimal places.
5. Negative inputs must raise a ValueError with a descriptive message.

Example Inputs:
- calculate_compound_interest(10000, 0.05, 3, 12) -> 11614.72
"""


def calculate_simple_interest(principal, rate, years):
    # Potential issue: no input validation for negative values or missing type hints
    interest = principal * rate * years
    return principal + interest


def calculate_compound_interest(principal: float, annual_rate: float, years: int, compounds_per_year: int = 12) -> float:
    # Potential issue: division by zero if compounds_per_year == 0
    # Potential issue: uses float instead of Decimal for financial calculation
    amount = principal * ((1 + annual_rate / compounds_per_year) ** (compounds_per_year * years))
    return round(amount, 2)
