
# Billing Bugs – Vaigai Parcel Service

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | `round_up_kg()` | Weight is rounded down instead of up. | Used `int()` which removes the decimal part. | Used `math.ceil()` to round up the weight. | Added a test with 2.3 kg and checked that the result is 3 kg. |
| 2 | `chargeable_weight()` | The lower of actual and volumetric weight is selected. | Used `min()` instead of `max()`. | Used `max()` to select the higher weight. | Tested cases where volumetric weight is higher and where actual weight is higher. |
| 3 | `parse_amount()` | Amounts containing commas cannot be converted correctly. | Commas were not removed before converting to an integer. | Removed commas and extra spaces before conversion. | Tested `"Rs 1,250"` and `" 980 "`. |
| 4 | `discount_percent()` | Discount is not applied exactly at the slab limits. | Used `>` instead of `>=`. | Changed the comparison to `>=`. | Tested amounts of 4999, 5000, 19999 and 20000. |
| 5 | `add_line()` | Invoice lines from separate calls can share the same list. | Used a mutable empty list as the default argument. | Changed the default to `None` and created a new list inside the function. | Called the function twice without passing a list and checked that the lists were separate. |
| 6 | `invoice_total()` | The first invoice line is excluded from the subtotal. | The loop started at index 1 instead of index 0. | Changed the loop to start at index 0. | Tested invoices with two lines, one line and no lines. |
    