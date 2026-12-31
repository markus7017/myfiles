# Null Safety and Compiler Pitfalls

<!-- KEYWORDS: @NonNullByDefault, @Nullable, boxed DTO fields, DTO data only, compound guard, Outer.@Nullable Inner, ternary null check, auto-unboxing, @NonNull element type, unused field, {@link} import, switch scope, Gson fromJson JsonElement, JDT, ECJ -->

## Null Safety

- Annotate every non-DTO class with `@NonNullByDefault`, test classes included; the add-ons repo does not set it through `package-info.java` (checked 2026-12-31).
- Fields that may be null must be annotated `@Nullable`.
- DTO fields use boxed types (`Boolean`, `Double`, `Integer`) so absent JSON fields deserialize to `null` rather than a primitive default.
- Never compare boxed DTO fields directly — use the binding's null-safe accessors (e.g. `getBool()`, `getDouble()`, `getString()`, `getInteger()`) where available.
- **DTOs hold data only, never logic.** A class named `*DTO` (or otherwise clearly a data holder for a wire format) gets fields/constants only — no static helper or predicate methods. Domain logic (predicates, lookups, formatting) belongs in a plain util class instead. Decide up front whether a new small helper class is a DTO or a util; don't let one grow into the other.

## Common Pitfalls

### JDT / Compiler

- **Compound-condition field guard:** `if (obj.field != null && obj.field.sub != null)` — JDT warns on `obj.field` accesses in the body because `field` is mutable. Fix: extract to a local before the guard:
  ```java
  T f = obj.field;
  if (f != null) {
      SubT g = f.sub;
      if (g != null) { /* use g */ }
  }
  ```
  Same in constructors: `T tmp = new T(); tmp.x = v; this.field = tmp;` — never `this.field = new T(); this.field.x = v;`.

- **Qualified nested-type `@Nullable`:** annotation goes before the last simple name:
  ```java
  public Outer.@Nullable Inner field;  // CORRECT
  public @Nullable Outer.Inner field;  // COMPILE ERROR
  ```

- **Ternary does not flow-analyze null checks:** `x != null ? x.booleanValue() : fallback` still warns. Extract to a local: `Foo local = x; boolean v = local != null ? local.booleanValue() : fallback;`

- **`@Nullable Integer` auto-unboxing in conditional:** `field != null ? field : 0` warns on the truthy branch because ECJ re-reads the field. Extract: `Integer v = field; result = v != null ? v : 0;`

- **Javadoc `{@link}` imports:** JDT fires "import never used" for imports used only in `{@link}`. This is a JDT false positive — keep the import, keep the `{@link}`. The warning is acceptable (0 errors, does not block CI).

- **Unused field vs unused assignment:** "field value is never used" fires when a field is written but never read. Common cause: constructor assigns a parameter to a field then passes the *parameter* (not the field) to a method. Fix: remove the field, pass the constructor parameter directly.

- **"Unsafe null type conversion" on a generic collection field — fix the field's element-type annotation, not the call site:** when a field is declared `@Nullable ArrayList<SomeType>` (outer nullability specified, element type left unannotated) and a value with a differently-annotated element type is assigned into it, JDT warns at the assignment. The fix belongs on the **field declaration** — annotate the element type explicitly to match how it's actually used, e.g. `@Nullable ArrayList<@NonNull SomeType> field;` — not on the local variable at each call site. Annotating a call-site local instead just shifts the warning (or, under a class-level `@NonNullByDefault`, produces a new "redundant nullness annotation" warning, since the default already makes unannotated type arguments non-null). Check sibling fields of the same shape for the established pattern before picking an annotation. Found 2026-07 in `Shelly1ApiJsonDTO.ShellySettingsGlobal.dimmers` — the sibling `ShellySettingsStatus.dimmers` field already had the correct `@Nullable ArrayList<@NonNull X>` shape, which is what fixed it.

### Java / Gson

- **`switch` block scope:** all `case` labels of one `switch` share one scope, so a local declared with a type in one `case` cannot be redeclared with a type in a sibling `case` ("variable already defined"); reuse the name bare or pick a new one.
- **Gson tree vs. streaming reader:** `fromJson(JsonElement, Class)` silently truncates a fractional number merged onto an `Integer` field, unlike `fromJson(String, Class)`; a `JsonArray` merged onto a scalar field throws `JsonSyntaxException` with either reader.
  Verify exception claims empirically instead of assuming streaming-reader behavior.
