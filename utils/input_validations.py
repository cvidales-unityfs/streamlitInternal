from schwifty import IBAN, BIC
import pycountry
# -----------------------------
# Validate IBAN
# -----------------------------
def is_valid_iban(iban_str: str) -> bool:
    try:
        IBAN(iban_str)   # will raise ValueError if invalid
        return True
    except ValueError:
        return False

# -----------------------------
# Validate BIC
# -----------------------------
def is_valid_bic(bic_str: str) -> bool:
    try:
        BIC(bic_str)     # will raise ValueError if invalid
        return True
    except ValueError:
        return False

# -----------------------------
# Extract IBAN country (2-letter ISO)
# -----------------------------
def get_iban_country(iban_str: str) -> str | None:
    try:
        iban = IBAN(iban_str)
        return pycountry.countries.get(alpha_2=iban.country_code).alpha_3
    except ValueError:
        return None


def is_valid_routing_number(rn: str) -> bool:
    # Must be exactly 9 digits
    if not rn.isdigit() or len(rn) != 9:
        return False
    
    # ABA checksum: (3(d1 + d4 + d7) + 7(d2 + d5 + d8) + (d3 + d6 + d9)) % 10 == 0
    digits = list(map(int, rn))
    checksum = (
        3 * (digits[0] + digits[3] + digits[6]) +
        7 * (digits[1] + digits[4] + digits[7]) +
        (digits[2] + digits[5] + digits[8])
    )
    return checksum % 10 == 0