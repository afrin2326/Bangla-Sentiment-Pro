from src.owner.owner_queries import (
    get_all_products,
    get_low_stock_products,
    get_total_sales,
    get_total_products
)

print("\n===== ALL PRODUCTS =====")
for product in get_all_products():
    print(product)

print("\n===== LOW STOCK PRODUCTS =====")
for product in get_low_stock_products():
    print(product)

print("\n===== TOTAL SALES =====")
print(get_total_sales())

print("\n===== TOTAL PRODUCTS =====")
print(get_total_products())