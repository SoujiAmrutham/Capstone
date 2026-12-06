"""Seed data for the local customer-support simulation."""

ORDERS: dict[str, dict[str, str]] = {
    "ORD-1001": {
        "customer_id": "customer-1",
        "status": "in transit",
        "eta": "2026-12-09",
        "carrier": "Northstar",
        "amount": "49.99",
    },
    "ORD-1002": {
        "customer_id": "customer-1",
        "status": "delivered",
        "eta": "2026-12-02",
        "carrier": "ParcelPost",
        "amount": "18.50",
    },
    "ORD-2001": {
        "customer_id": "customer-2",
        "status": "label created",
        "eta": "2026-12-12",
        "carrier": "Northstar",
        "amount": "125.00",
    },
}

POLICIES: dict[str, dict[str, str]] = {
    "POL-101": {
        "customer_id": "customer-1",
        "status": "active",
        "coverage": "accidental damage and theft",
        "expires": "2027-06-30",
    },
    "POL-202": {
        "customer_id": "customer-2",
        "status": "active",
        "coverage": "accidental damage",
        "expires": "2027-10-15",
    },
}
