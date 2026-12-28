# QUIPU/2.1 Schema-First Protocol & OpenAPI 3.1.0 / JSON Schema 2020-12 Specification

- **Document Status**: Draft Normative Protocol Specification
- **Protocol Versions**: `QUIPU/2.1` (Schema-First), `QUIPU/2.0` (Backward Compatible), `QUIPU/1.0` (Legacy Compatible)
- **Default Schema URI**: `https://tqr.org/schemas/quipu/2.1`
- **Default Schema Dialect**: `json-schema-2020-12` (`https://json-schema.org/draft/2020-12/schema`)
- **OpenAPI Alignment**: OpenAPI Specification `3.1.0` (`https://spec.openapis.org/oas/3.1/dialect/base`)
- **Meta-Schema**: `quipu-2.1.schema.json`
- **Media Type**: `application/quipu` (`.quipu`)
- **Default Wire Header**: `~= QUIPU/2.1 id="<doc_id>" mode=sealed schema="https://tqr.org/schemas/quipu/2.1" dialect="json-schema-2020-12"`

---

## 1. Abstract & Normative Inheritance

`QUIPU/2.1` extends [`QUIPU/2.0` & `QUIPU/1.0`](QUIPU_FORMAT_SPECIFICATION.md) as a **strict, 100% backward-compatible superset** (`QUIPU/1.0 ⊂ QUIPU/2.0 ⊂ QUIPU/2.1`).

The key words "**MUST**", "**MUST NOT**", "**REQUIRED**", "**SHALL**", "**SHALL NOT**", "**SHOULD**", "**SHOULD NOT**", "**RECOMMENDED**", "**MAY**", and "**OPTIONAL**" are interpreted per BCP 14 (RFC 2119, RFC 8174).

### 1.1 Design Goals
1. **Schema-First Contracts**: Embed JSON Schema Draft 2020-12 and OpenAPI 3.1.0 API/tool contracts directly inside `.quipu` packets alongside typed `@table` data and cryptographic `=~` seals.
2. **Lossless Bidirectional Projection**: Project losslessly between `QUIPU/2.1` ASTs, JSON Schema Draft 2020-12, and OpenAPI 3.1.0 documents.
3. **Offline Determinism & Zero-Dependency Core**: Evaluate all static verification laws (`QLAW_01`..`QLAW_12`) without network I/O or mandatory third-party schema libraries.
4. **100% Backward Compatibility**: All valid `QUIPU/1.0` and `QUIPU/2.0` documents parse, canonicalize, and verify identically under `QUIPU/2.1` engines.

---

## 2. Wire Header & Dialect Attributes

A `QUIPU/2.1` document MUST begin with the wire header:

```quipu
~= QUIPU/2.1 id="<doc_id>" mode=sealed schema="https://tqr.org/schemas/quipu/2.1" dialect="json-schema-2020-12"
```

### 2.1 Header Attributes
| Attribute | Required | Allowed Values / Format | Default |
| :--- | :---: | :--- | :--- |
| `id` | Yes | `[A-Za-z0-9_.\-:]+` | — |
| `mode` | No | `sealed` \| `lax` | `sealed` |
| `schema` | No | URI string (e.g., `https://tqr.org/schemas/quipu/2.1`) | `null` |
| `dialect` | No | `json-schema-2020-12` \| `openapi-3.1` \| URI | `json-schema-2020-12` |
| `admin_tier` | No | `working` \| `summary` \| `hybrid` | `null` |
| `tag` | No | Safe tag string (`<= 128` chars) | `null` |
| `parent` | No | Parent knot ID (`<prefix>-<12hex>` \| `none`) | `null` |
| `hub` | No | Hub identifier string | `null` |

Canonical serialization (`serialize_quipu_body`) emits header attributes in deterministic order: `id`, `mode`, `schema`, `dialect`, `admin_tier`, `tag`, `parent`, `hub` (omitting `null` optional fields).

---

## 3. OpenAPI 3.1.0 & JSON Schema 2020-12 Structural Blocks

In `QUIPU/2.1`, top-level schema and API contract blocks use standard QUIPU map keys prefixed with `@` (quoted as `"@info"` or bare if valid `IDENT`—note `@` is a `PUNCT` token in the QUIPU lexer, so `@`-prefixed keys in wire text are written as `"@info"`, `"@schema"`, `"@components"`, `"@paths"`, `"@operations"`, `"@contracts"`, `"$ref"`, `"$defs"`, or mapped transparently in AST/JSON).

### 3.1 Top-Level Blocks
| Block Key | OpenAPI 3.1 / JSON Schema Equivalent | Purpose |
| :--- | :--- | :--- |
| `@info` | OpenAPI `info` (`title`, `version`, `summary`, `description`, `license`, `contact`) | Human & machine metadata for the contract/packet |
| `@schema` | JSON Schema 2020-12 root schema object | Validates the document's data payload or `@table` rows |
| `@components` | OpenAPI `components` (`schemas`, `tables`, `contracts`, `links`, `webhooks`, `securitySchemes`) | Reusable, `$ref`-addressable definitions |
| `@paths` | OpenAPI `paths` (`PathItem` -> `get`/`post`/`put`/`delete`/`patch`) | HTTP/REST endpoint I/O & response descriptors |
| `@operations` | Typed tool/RPC/MCP operation descriptors (`input`, `output`, `errors`, `idempotent`) | Agentic/MCP/CLI typed operation contracts |
| `@contracts` | Invariant & SLA bindings (`preconditions`, `postconditions`, `invariants`) | Behavioral & data-plane contracts |

### 3.2 Reusable `@components` Sub-Registries
- `schemas`: Named JSON Schema Draft 2020-12 objects.
- `tables`: Named `@table` column & top-cord schema templates.
- `contracts`: Named behavioral/SLA contract definitions.
- `links`: OpenAPI 3.1 `Link` objects connecting operation outputs to downstream inputs.
- `webhooks`: OpenAPI 3.1 `webhooks` event payload descriptors.
- `securitySchemes`: OpenAPI 3.1 `securitySchemes` (`apiKey`, `http`, `oauth2`, `openIdConnect`, `mutualTLS`).

---

## 4. JSON Schema Draft 2020-12 Type System & `$ref` Semantics

### 4.1 Type System & Nullability
`QUIPU/2.1` supports the full JSON Schema Draft 2020-12 type system:
- **Primitive & Compound Types**: `"null"`, `"boolean"`, `"object"`, `"array"`, `"number"`, `"integer"`, `"string"`.
- **Nullable Type Arrays**: `type: ["string", "null"]` (OpenAPI 3.1 style) is isomorphic to QUIPU column shorthand `str?` (`int?`, `float?`, `bool?`).
- **Strict `bool` vs `int` Separation**: Python/JSON `true` and `false` MUST NOT match `type: "integer"` or `type: "number"`.
- **Composition & Polymorphism**: `oneOf`, `anyOf`, `allOf`, `not`, plus OpenAPI `discriminator` (`propertyName`, `mapping`).
- **Value & String Constraints**: `const`, `enum`, `pattern` (ECMA-262 / Python `re` bounded `<= 512` chars), `format` (`date-time`, `date`, `time`, `email`, `uri`, `uuid`, `ipv4`, `ipv6`, `sha256`), `minLength`, `maxLength`.
- **Numeric & Array/Object Bounds**: `minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`, `multipleOf`, `minItems`, `maxItems`, `uniqueItems`, `items`, `prefixItems`, `minProperties`, `maxProperties`, `required`, `properties`, `additionalProperties`.

### 4.2 `$ref` Resolution (`#/...` & `quipu://<knot>#/...`)
- **Internal JSON Pointer**: `"$ref": "#/components/schemas/User"` or `"$ref": "#/$defs/Address"` resolves against the current document root using RFC 6901 JSON Pointer unescaping (`~1` -> `/`, `~0` -> `~`).
- **Cross-Knot URI**: `"$ref": "quipu://<knot-id>#/components/schemas/..."` references a component in another sealed QUIPU knot. In offline mode without a `resolver` callback/registry, `QLAW_12_REF_INTEGRITY` validates URI syntax (`quipu://<id>#/<pointer>`); when a `resolver` is supplied, it resolves and validates the target schema.
- **Sibling Keywords (2020-12)**: Per JSON Schema Draft 2020-12, keywords adjacent to `$ref` (such as `description`, `default`, or additional constraints) are permitted and evaluated alongside the referenced schema.

---

## 5. Lossless Bidirectional Projection (`QUIPU/2.1 <-> JSON Schema 2020-12 / OpenAPI 3.1.0`)

1. **`quipu_to_openapi_3_1(doc)`**:
   - Emits `{"openapi": "3.1.0", "jsonSchemaDialect": "https://json-schema.org/draft/2020-12/schema", "info": ..., "paths": ..., "components": ..., "webhooks": ...}`.
   - Projects `@operations` into `x-quipu-operations` (and synthesizes `paths` entries when `path`/`method` are present) and `@contracts` into `x-quipu-contracts`.
   - Projects `@table` column definitions (`col: str?`) into `type: ["string", "null"]` array-of-objects schemas.
2. **`openapi_3_1_to_quipu(spec)`**:
   - Converts an OpenAPI 3.1.0 dict into a canonical `QUIPU/2.1` `QuipuDocument` with `@info`, `@components`, `@paths`, `@webhooks` (if present), and `x-quipu-operations` -> `@operations`.
3. **`quipu_to_json_schema_2020_12(doc)` / `json_schema_2020_12_to_quipu(schema)`**:
   - Extracts or wraps a standalone JSON Schema Draft 2020-12 document (`$schema`, `$defs`, `type`, `properties`, etc.) losslessly.

---

## 6. Static Verification Laws (`QLAW_11` & `QLAW_12`)

`QUIPU/2.1` inherits all 10 laws (`QLAW_01`..`QLAW_10`) from `QUIPU/2.0` and adds two schema-first laws:

### 6.1 `QLAW_11_SCHEMA_CONFORMANCE`
1. If `@info` is present, it MUST be a mapping containing non-empty string `title` and `version`.
2. If `@schema` is present, it MUST be a valid schema object (or boolean) and any inline data payload (or `@table` rows mapped to dicts) MUST conform to `@schema` across all Draft 2020-12 constraints (`type`, `required`, `properties`, `additionalProperties`, `items`, `prefixItems`, `enum`, `const`, `oneOf`, `anyOf`, `allOf`, `not`, `discriminator`, `minimum`/`maximum`, `minLength`/`maxLength`, `pattern`, `format`, `minItems`/`maxItems`, `uniqueItems`).
3. If `@operations` or `@paths` are present, every operation descriptor MUST have valid schema objects for `input`/`requestBody` and `output`/`responses`.

### 6.2 `QLAW_12_REF_INTEGRITY`
1. Every `$ref` string in `@schema`, `@components`, `@paths`, `@operations`, or `@contracts` MUST be either:
   - A valid RFC 6901 internal JSON Pointer starting with `#/` that resolves to an existing node in the document, OR
   - A syntactically valid cross-knot URI matching `^quipu://[A-Za-z0-9_.\-:]+#/[A-Za-z0-9_./~%\-]+$` (and resolving if a local `resolver` is provided).
2. `$ref` resolution MUST be **acyclic** along any active resolution chain and bounded by `MAX_REF_DEPTH = 32` and `MAX_REF_EXPANSIONS = 1_024` (CWE-776 / CWE-674 guard).
3. `discriminator.mapping` values (if present) MUST resolve to valid `$ref` targets.

---

## 7. CLI & Conformance

The `quipu` CLI provides `quipu schema` with sub-actions:
- `quipu schema validate --file <doc.quipu>`
- `quipu schema to-openapi --file <doc.quipu>`
- `quipu schema from-openapi --file <spec.json>`
- `quipu schema to-json-schema --file <doc.quipu>`
- `quipu schema from-json-schema --file <schema.json>`
- `quipu schema meta-schema` (prints the canonical JSON Schema Draft 2020-12 meta-schema)
