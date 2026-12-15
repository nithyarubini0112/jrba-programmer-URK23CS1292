
# Billing Module – Bug Fix Report

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | round_up_kg | Decimal weights are rounded down | Used int() | Used math.ceil() | Failing test with 2.3 kg |
| 2 | chargeable_weight | Lower weight is selected | Used min() | Used max() | Tests comparing actual and volumetric weight |
| 3 | parse_amount | Comma-separated amounts cannot be parsed | Comma not removed | Removed commas before int conversion | Amount parsing tests |
| 4 | discount_percent | Exact threshold amounts do not qualify | Used > instead of >= | Changed to >= | Boundary-value tests |
| 5 | add_line | Separate invoices share the same list | Mutable default argument | Used None and created a new list | Independent-list test |
| 6 | invoice_total | First invoice line is ignored | Loop starts at index 1 | Used sum() across all lines | Invoice calculation tests |
