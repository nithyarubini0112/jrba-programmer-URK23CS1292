
import math
import re


# 1. Custom Exception
class InvalidStatusError(Exception):
    """Raised when an invalid parcel status change is attempted."""
    pass


# 2. Base Parcel Class
class Parcel:

    def __init__(self, parcel_id, sender, destination, weight_kg):

        # Validate parcel ID
        if not isinstance(parcel_id, str) or not re.fullmatch(r"VPS\d{4}", parcel_id):
            raise ValueError(
                "parcel_id must be VPS followed by exactly 4 digits"
            )

        # Validate sender
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")

        # Validate destination
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")

        # Validate weight
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError("Weight must be a number")

        if not (0 < weight_kg <= 30):
            raise ValueError("Weight must be more than 0 and at most 30 kg")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg

        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Round weight up to the next whole kilogram."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Calculate parcel charge in subclasses."""
        raise NotImplementedError

    def advance(self):
        """Advance parcel to the next delivery status."""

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
        """Mark a parcel as returned."""

        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(
                f"Cannot return parcel from {self.status}"
            )

        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        """Convert parcel information into a dictionary."""

        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge()
        }

    def __repr__(self):
        return (
            f"{self.__class__.__name__}("
            f"'{self.parcel_id}', '{self.destination}', "
            f"{self.weight_kg} kg, {self.status})"
        )


# 3. Standard Parcel Class
class StandardParcel(Parcel):

    service = "standard"

    def charge(self):
        """Standard charge: Rs. 40 + Rs. 20 per billable kg."""
        return 40 + (20 * self.billable_kg())


# 4. Express Parcel Class
class ExpressParcel(Parcel):

    service = "express"

    def charge(self):
        """Express charge: Rs. 60 + Rs. 30 per billable kg."""
        return 60 + (30 * self.billable_kg())


# 5. Fragile Parcel Class
class FragileParcel(StandardParcel):

    service = "fragile"

    def charge(self):
        """Standard charge plus Rs. 25 handling fee."""
        return super().charge() + 25


# 6. Parcel Factory Function
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the appropriate parcel subclass."""

    normalized_service = (
        "".join(service.split()).lower()
        if isinstance(service, str)
        else ""
    )

    parcel_classes = {
        "standard": StandardParcel,
        "express": ExpressParcel,
        "fragile": FragileParcel
    }

    if normalized_service not in parcel_classes:
        raise ValueError(f"Unknown service: {service}")

    parcel_class = parcel_classes[normalized_service]

    return parcel_class(
        parcel_id,
        sender,
        destination,
        weight_kg
    )


# 7. Hub Class
class Hub:

    def __init__(self, name):
        self.name = name
        self.parcels = {}

    def add(self, parcel):
        """Add a parcel to the hub."""

        if parcel.parcel_id in self.parcels:
            raise ValueError(
                f"Duplicate parcel id: {parcel.parcel_id}"
            )

        self.parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Find parcel by its ID or return None."""
        return self.parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels for a destination in insertion order."""

        return [
            parcel
            for parcel in self.parcels.values()
            if parcel.destination == destination
        ]

    def count_by_status(self):
        """Count parcels grouped by their current status."""

        counts = {}

        for parcel in self.parcels.values():
            counts[parcel.status] = (
                counts.get(parcel.status, 0) + 1
            )

        return counts

    def total_revenue(self):
        """Calculate revenue excluding returned parcels."""

        return sum(
            parcel.charge()
            for parcel in self.parcels.values()
            if parcel.status != "RETURNED"
        )

    def __len__(self):
        return len(self.parcels)

    def __iter__(self):
        return iter(self.parcels.values())
