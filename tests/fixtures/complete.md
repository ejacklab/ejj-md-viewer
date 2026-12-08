---
format_version: 1
id: pump.control
kind: rule
category: testing-and-quality
severity: must
checks: []
---
# Pump control

Keep the measured value and its unit.

## Limits

- Stop the pump.
- Record the result.

| State | Value |
| --- | --- |
| Ready | 42 kPa |

```python
print("42 kPa")
```

```mermaid
flowchart TD
  A[Read pressure] --> B[Record result]
```
