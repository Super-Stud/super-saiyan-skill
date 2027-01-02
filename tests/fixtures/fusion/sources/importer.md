# Importer Contract v1

## Compute quantities

For either report mode, the identity of an order is `(store, order_id)`. Count only its highest numbered revision. Multiple rows at that revision with identical quantities count once. If they disagree on quantity, exclude that order from preview totals and flag it. Hold final publication until the conflict is resolved.
