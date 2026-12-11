
import math
import re


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status change is attempted."""
    pass


class Parcel:
    """Base class representing a courier parcel."""

    def __init__(self, parcel_id, sender, destination, weight_kg):

        if not isinstance(parcel_id, str) or not re.fullmatch(r"VPS\d{4}", parcel_id):
            raise ValueError("Invalid parcel ID")

        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")

        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")

        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError("Weight must be a number")

        if not (0 < weight_kg <= 30):
            raise ValueError("Weight must be greater than 0 and at most 30 kg")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg

        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return the weight rounded up to at least one kilogram."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Calculate the parcel delivery charge."""
        raise NotImplementedError("Subclass must implement charge()")

    def advance(self):
        """Move the parcel to the next delivery status."""
        transitions = {
            "BOOKED": "IN_TRANSIT",
            "IN_TRANSIT": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED"
        }

        if self.status not in transitions:
            raise InvalidStatusError(
                f"Cannot advance parcel from {self.status}"
            )

        self.status = transitions[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Mark an eligible parcel as returned."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(
                f"Cannot return parcel from {self.status}"
            )

        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        """Return parcel details as a dictionary."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge()
        }

    def __repr__(self):
        """Return a readable parcel representation."""
        return (
            f"{self.__class__.__name__}("
            f"'{self.parcel_id}', '{self.destination}', "
            f"{self.weight_kg} kg, {self.status})"
        )


class StandardParcel(Parcel):
    """Parcel using standard delivery service."""

    service = "standard"

    def charge(self):
        """Calculate standard delivery charges."""
        return 40 + (20 * self.billable_kg())


class ExpressParcel(Parcel):
    """Parcel using express delivery service."""

    service = "express"

    def charge(self):
        """Calculate express delivery charges."""
        return 60 + (30 * self.billable_kg())


class FragileParcel(StandardParcel):
    """Fragile parcel with an additional handling charge."""

    service = "fragile"

    def charge(self):
        """Calculate standard charges plus fragile handling."""
        return super().charge() + 25


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the appropriate parcel based on the service name."""

    service_classes = {
        "standard": StandardParcel,
        "express": ExpressParcel,
        "fragile": FragileParcel
    }

    service_name = service.strip().lower() if isinstance(service, str) else ""

    if service_name not in service_classes:
        raise ValueError(f"Unknown service: {service}")

    parcel_class = service_classes[service_name]

    return parcel_class(parcel_id, sender, destination, weight_kg)


class Hub:
    """Manage parcels belonging to a courier hub."""

    def __init__(self, name):
        self.name = name
        self.parcels = {}

    def add(self, parcel):
        """Add a parcel while preventing duplicate parcel IDs."""
        if parcel.parcel_id in self.parcels:
            raise ValueError(
                f"Duplicate parcel id: {parcel.parcel_id}"
            )

        self.parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Find a parcel using its ID."""
        return self.parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels for a destination in insertion order."""
        return [
            parcel for parcel in self.parcels.values()
            if parcel.destination == destination
        ]

    def count_by_status(self):
        """Count parcels grouped by their current status."""
        counts = {}

        for parcel in self.parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1

        return counts

    def total_revenue(self):
        """Calculate revenue excluding returned parcels."""
        return sum(
            parcel.charge()
            for parcel in self.parcels.values()
            if parcel.status != "RETURNED"
        )

    def __len__(self):
        """Return the number of parcels in the hub."""
        return len(self.parcels)

    def __iter__(self):
        """Iterate through parcels in insertion order."""
        return iter(self.parcels.values())
