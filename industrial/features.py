# Canonical input feature schema.
# Preserve feature names and order across the loader,
# models, tests, and application.

FEATURES = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]

# Binary classification target:
# 0 = No machine failure, 1 = Machine failure.
TARGET = "Machine failure"

# Exclude identifiers and failure-type indicators
# to prevent identifier dependence and target leakage.
EXCLUDED = [
    "UDI",
    "Product ID",
    "TWF",
    "HDF",
    "PWF",
    "OSF",
    "RNF",
]