from typing import Dict, Any

EU_COUNTRIES = {"DE","FR","IT","ES","NL","BE","AT","PL","SE","DK","FI","IE","PT","CZ","HU","RO","BG","GR","HR","LT","LV","EE","LU","SI","SK","MT","CY"}
GCC_COUNTRIES = {"AE","SA","QA","KW","BH","OM"}

def classify_vat(rec: Dict[str, Any]) -> str:
    """Simple MVP VAT classification.
    - 'medical' type -> often exempt/zero -> return 'exempt' (MVP simplification).
    - Cross-border B2B in EU with valid customer VAT -> 'reverse_charge' (treated as zero-rated for seller).
    - GCC vendors -> standard (5%) unless medical -> zero-rated/exempt in MVP.
    - Otherwise: 'standard'.
    """
    inv_type = (rec.get("invoice_type") or "").lower()
    vendor_country = rec.get("vendor_country") or ""
    cust_vat = rec.get("customer_tax_id") or ""
    vendor_vat = rec.get("vendor_tax_id") or ""

    if "medical" in inv_type:
        return "exempt"

    # EU cross-border B2B reverse charge (very simplified)
    if vendor_country in EU_COUNTRIES:
        if cust_vat and (len(cust_vat) >= 8) and (not cust_vat.startswith(vendor_vat[:2])):
            return "reverse_charge"

    # GCC baseline
    if vendor_country in GCC_COUNTRIES:
        if "medical" in inv_type:
            return "exempt"
        return "standard"

    return "standard"
