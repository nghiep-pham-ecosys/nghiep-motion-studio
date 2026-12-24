"""What the choice costs, with the list prices in the examples of two AWS pricing pages (read 2026-12-24). Written for
this video; run: python3 cost_sketch.py. A sketch: check the price of your Region, and KMS and Lambda costs are left out.
https://aws.amazon.com/secrets-manager/pricing/ and https://aws.amazon.com/systems-manager/pricing/
"""
SECRET_MONTH, CALLS_10K = 0.40, 0.05  # USD
MONTH_S = 30 * 24 * 3600

print("2 passwords and 30 plain settings, storage per month")
print(f"  all 32 in Secrets Manager                        ${32 * SECRET_MONTH:.2f}")
print(f"  2 in Secrets Manager, 30 standard parameters     ${2 * SECRET_MONTH:.2f}")
print("one secret, calls per month")
for label, calls in (("read on every request, 100 per second", 100 * MONTH_S),
                     ("10 app copies, each reads once per hour", 10 * 24 * 30)):
    print(f"  {label:<40} {calls:>11,} calls  ${calls / 10_000 * CALLS_10K:,.2f}")
