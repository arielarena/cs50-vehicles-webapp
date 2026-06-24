from flask import redirect, session
from functools import wraps


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


def usd(value):
    """Format value as USD."""
    return f"${value:,.2f}"


def check_card(number):
    """Check validity of a card"""
    # Get its length
    length = len(number)
    # Possible lengths: 15 for AmEx, 16 for MasterCard and Visa and 13 for Visa
    if length != 15 and length != 16 and length != 13:
        return "invalid"
    # Check Luhn's Algorithm
    check = algorithm_card(number, length)
    if check == "invalid":
        return "invalid"
    # Check for AmEx
    if length == 15:
        # Possible AmEx number: 34- or 37-
        if number[0] == "3" and (number[1] == "4" or number[1] == "7"):
            return "amex"
        else:
            return "invalid"
    # Check for MC and Visa
    elif length == 16:
        # Possible MC number: 51-, 52-, 53-, 54- or 55-
        if number[0] == "5" and (number[1] == "1" or number[1] == "2" or number[1] == "3" or number[1] == "4" or number[1] == "5"):
            return "mastercard"
        # Possible Visa number: 4-
        elif number[0] == "4":
            return "visa"
        else:
            return "invalid"
    # Check for Visa
    elif length == 13:
        # Possible Visa number: 4-
        if number[0] == "4":
            return "visa"
        else:
            return "invalid"


def algorithm_card(number, length):
    """Luhn's Algorithm"""
    # Prepare variables for sums
    sum_not_end = 0
    sum_end = 0
    tmp = 0
    # Check for even card length (16 is the only even number possible)
    if length == 16:
        # Create cursor
        cursor = 0
        # Iterate over each digit of the card's number 
        for _ in number:
            # Begin checking Luhn's Algorithm
            # Check if the position of the digit is even or odd (starting from the end)
            tmp = (length - cursor) % 2
            # If it is even, add it to the total sum of all digits in even positions
            if tmp == 0:
                sum_end += int(number[length - cursor - 1])
            # If it is odd, multiply it by two and check if greater than or equal to 10
            else:
                tmp2 = str(int(number[length - cursor - 1]) * 2)
                # If it is greater than or equal to 10, add both digits separately to the total sum of all digits in odd positions
                if len(tmp2) > 1:
                    sum_not_end += int(tmp2[0]) + int(tmp2[1])
                # If it is just one digit (less than 10), add it to the total sum of all digits in odd positions
                else:
                    sum_not_end += int(tmp2)
            # Update cursor
            cursor += 1
        # Sum both variables
        total = sum_end + sum_not_end
        # If the sum is divisible by 10, then it is valid, else invalid
        if total % 10 != 0:
            return "invalid"
    # Check for odd card length (13 and 15 are the only odd numbers possible)
    else:
        # Create cursor
        cursor = 0
        # Iterate over each digit of the card's number 
        for _ in number:
            # Begin checking Luhn's Algorithm
            # Check if the position of the digit is even or odd (starting from the end)
            tmp = (length - cursor) % 2
            # If it is odd, add it to the total sum of all digits in odd positions
            if tmp != 0:
                sum_end += int(number[length - cursor - 1])
            # If it is even, multiply it by two and check if greater than or equal to 10
            else:
                tmp2 = str(int(number[length - cursor - 1]) * 2)
                # If it is greater than or equal to 10, add both digits separately to the total sum of all digits in even positions
                if len(tmp2) > 1:
                    sum_not_end += int(tmp2[0]) + int(tmp2[1])
                # If it is just one digit (less than 10), add it to the total sum of all digits in even positions
                else:
                    sum_not_end += int(tmp2)
            # Update cursor
            cursor += 1
        # Sum both variables
        total = sum_end + sum_not_end
        # If the sum is divisible by 10, then it is valid, else invalid
        if total % 10 != 0:
            return "invalid"