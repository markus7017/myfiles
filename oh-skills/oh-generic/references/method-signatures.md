# openHAB Core — Common Method Signatures

<!-- KEYWORDS: Units.WATT, Units.VAR, Units.VOLT_AMPERE, Units.KILOWATT_HOUR, Units.VOLT, Units.AMPERE, Units.HERTZ, MetricPrefix, QuantityType, openHAB core, org.openhab.core.library.unit -->

Verified signatures from openHAB core, reusable across bindings. Prefer this over reading from
`~/.m2/`. Keep a binding-specific `method-signatures.md` for the binding's own internal classes,
pointing back here for the shared openHAB-core parts.

If a method you need is missing, ask the user to add it here before proceeding.

---

## `org.openhab.core.library.unit.Units`

```java
// Available unit constants (not exhaustive)
Units.WATT             // W   — active power, Number:Power
Units.VAR              // VAR — reactive power, Number:Power
Units.VOLT_AMPERE      // VA  — apparent power, Number:Power
Units.KILOWATT_HOUR    // kWh — energy, Number:Energy
Units.VOLT             // V   — voltage, Number:ElectricPotential
Units.AMPERE           // A   — current, Number:ElectricCurrent
Units.HERTZ            // Hz  — frequency, Number:Frequency
Units.PERCENT          // %   — dimensionless ratio
Units.SECOND           // s   — time
Units.MINUTE           // min — time
Units.DEGREE_ANGLE     // °   — angle (wind direction, tilt)
Units.METRE_PER_SECOND // m/s — speed (Number:Speed; wind speed, gust speed)

// MetricPrefix constructions
MetricPrefix.HECTO(SIUnits.PASCAL).asType(Pressure.class)  // hPa — Number:Pressure
MetricPrefix.MILLI(SIUnits.METRE)                          // mm  — Number:Length
```

All three power units (`WATT`, `VAR`, `VOLT_AMPERE`) belong to the `Number:Power` item dimension
and are compatible with a `toQuantityType(double, int, Unit)`-style helper.
