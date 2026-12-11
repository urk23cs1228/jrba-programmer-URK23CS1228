
from models import *

print("===== TASK 2 TESTING =====")

# 1. Standard Parcel
p1 = make_parcel(
    "VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard"
)
print("Standard charge:", p1.charge())

# 2. Express Parcel
p2 = make_parcel(
    "VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express"
)
print("Express charge:", p2.charge())

# 3. Fragile Parcel
p3 = make_parcel(
    "VPS1003", "Arul Pharma", "Karur", 12, "fragile"
)
print("Fragile charge:", p3.charge())
print("Fragile is StandardParcel:", isinstance(p3, StandardParcel))

# 4. Maximum weight
p4 = StandardParcel("VPS1004", "A", "B", 30)
print("30 kg charge:", p4.charge())

# 5. Parcel status
p1.advance()
p1.advance()
p1.advance()
print("Parcel history:", p1.history)

# 6. Invalid status
try:
    p1.advance()
except InvalidStatusError:
    print("Invalid status: PASSED")

# 7. Hub management
hub = Hub("Tiruchirappalli")
hub.add(p1)
hub.add(p2)
hub.add(p3)

print("Hub parcel count:", len(hub))
print("Total revenue:", hub.total_revenue())

# 8. Find parcel
print("Find parcel:", hub.find("VPS1002"))
print("Unknown parcel:", hub.find("VPS9999"))

# 9. Duplicate parcel
try:
    hub.add(p2)
except ValueError as e:
    print("Duplicate check:", e)

# 10. Return parcel
p2.advance()
p2.mark_returned()

print("Revenue after return:", hub.total_revenue())
print("Status count:", hub.count_by_status())

# 11. Parcels for destination
print("Parcels for Karur:", len(hub.parcels_for("Karur")))

# 12. Hub iteration
print("Iteration count:", sum(1 for p in hub))

print("===== TESTING COMPLETED =====")
