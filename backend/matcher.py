from thefuzz import fuzz
from backend.utils import normalize_text, parse_date_smart, parse_number_smart
from datetime import datetime
import re

def generate_search_variations(val):
    """
    Generates a list of string variations for a given value (date or number).
    """
    variations = set()
    val_str = str(val)
    variations.add(normalize_text(val_str))

    # Try parsing as Date
    date_obj = parse_date_smart(val)
    if date_obj:
        # Standard formats
        variations.add(date_obj.strftime("%d/%m/%Y"))
        variations.add(date_obj.strftime("%d-%m-%Y"))
        variations.add(date_obj.strftime("%Y-%m-%d"))
        # Short year
        variations.add(date_obj.strftime("%d/%m/%y"))
        # Textual month (pt-br)
        months = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                  "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
        day = date_obj.day
        month_name = months[date_obj.month - 1]
        year = date_obj.year

        variations.add(f"{day} de {month_name} de {year}")
        variations.add(f"{day} de {month_name}") # Sometimes year is missing or separate

    # Try parsing as Number
    num_obj = parse_number_smart(val)
    if num_obj is not None:
        # 1234.56 -> "1.234,56", "1234,56", "1234.56"
        variations.add(f"{num_obj:.2f}".replace('.', ',')) # 1234,56
        variations.add(f"{num_obj:.2f}") # 1234.56

        # With thousands separator (pt-br)
        # format(1234.56, ",.2f") -> "1,234.56" (US) -> swap
        us_fmt = "{:,.2f}".format(num_obj)
        pt_fmt = us_fmt.replace(",", "X").replace(".", ",").replace("X", ".")
        variations.add(pt_fmt) # 1.234,56

        # Integer if .00
        if num_obj.is_integer():
            variations.add(str(int(num_obj)))

    return list(variations)

def check_match(page_text, criteria_dict, use_fuzzy=False, fuzzy_threshold=85):
    """
    Checks if the page_text contains the information specified in criteria_dict.
    """
    normalized_page_text = normalize_text(page_text)

    for col_name, (val, is_required, is_exact_override) in criteria_dict.items():
        if not is_required:
            continue

        if val is None or val == "":
            continue

        # Generate variations for "Smart" matching
        # If the user selected "Exact", we ONLY check the original string.
        # If "Exact" is FALSE, we check all smart variations.

        search_candidates = []
        if is_exact_override:
            search_candidates.append(normalize_text(str(val)))
        else:
            search_candidates = generate_search_variations(val)

        match_found = False

        for candidate in search_candidates:
            if not candidate: continue

            if is_exact_override:
                 if candidate in normalized_page_text:
                     match_found = True
                     break
            else:
                if use_fuzzy:
                    score = fuzz.token_set_ratio(candidate, normalized_page_text)
                    if score >= fuzzy_threshold:
                        match_found = True
                        break
                else:
                    if candidate in normalized_page_text:
                        match_found = True
                        break

        if not match_found:
            return False

    return True
