# Tests

<!-- KEYWORDS: unit tests, camelCase test names, AssertionError, RuntimeException, assertNotNull, Gson fromJson, Mockito, @SuppressWarnings null, StubApiClient, @author in tests, itests, bndrun -->

## Test Conventions

- **No Javadoc in unit test classes.** openHAB reviewers explicitly reject `/** ... @author ... */` at class level in test files. Correct structure: license header + package + `@NonNullByDefault` + `public class`.
- **Test method names must use camelCase only** — no underscores. Checkstyle `MethodName` rule flags underscore-separated names (SAT warning, flagged in PR review).
  - Pattern: `subjectExpectedBehavior()` — e.g. `floodDeviceProfileIsNotRelay`, `resolveNumMetersUsesRelayFallback`.
- **`RuntimeException` in tests is a PMD `AvoidThrowingRawExceptionTypes` violation.** Use `throw new AssertionError(e)` or propagate via `throws Exception`.
- **`assertNotNull` after `gson.fromJson()`:** Gson returns `@Nullable`; always add `assertNotNull(data)` before accessing any field to suppress JDT warnings on every subsequent access.
- **Mockito null warnings:** `mock()`, `eq()`, `any()`, `anyString()` produce JDT `Unsafe interpretation of method return type as @NonNull`. Suppress with `@SuppressWarnings({ "null" })` at class level.
- **`StubApiClient` / stub helpers:** if the stub just throws, do NOT add `@SuppressWarnings("unchecked")` — there is no unchecked cast and the annotation triggers a JDT warning.
- Tests that test the same class but test fundamentally different scenarios belong in separate test classes — do not combine unrelated setups into one test class to keep test output readable.
