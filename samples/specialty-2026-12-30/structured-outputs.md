# Lesson 2026-12-30: Structured outputs: what a JSON schema guarantees, and what your own code still checks

Track: study notes on building with Claude, lesson on structured outputs (notes of 23 December, corrected here against
the documentation). The tool-schema lesson of 2026-12-08 was about units in a tool schema and is not repeated.

The question of the lesson: **an LLM returns valid JSON with every field, and the temperature is -77 kelvin. Which
check should have stopped it?** Not the schema. A schema describes a shape.

Every rule about the API was read on 2026-12-24 on the documentation page linked next to it. The Python scripts run
offline. The text, the replies and the numbers in them are made up, and no API was called.

## Concept

- Two features. JSON outputs (`output_config.format` with a `json_schema`) set the format of the answer. Strict tool use
  (`strict: true`) does it for tool names and inputs. They share the same schema limits.
  https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- What the schema covers: valid JSON, the listed fields, the types, and `enum` values, "which the output matches
  exactly" on models later than Claude 5.5. On Claude 5.5 and earlier, the capitalization of an enum value can differ.
  https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models
- It is not a promise without exceptions. "In rare cases, a response might not match your schema." So look at
  `stop_reason` first: "Parse JSON output only when `stop_reason` is `end_turn`, and a strict tool's input only when it's
  `tool_use`." At `max_tokens` the JSON can be cut off. At `refusal` the message takes precedence over the schema. Models
  later than Claude 5.5 can also return `schema_enforcement_failed`.
  https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting
- What the schema cannot say here: `minimum`, `maximum` and `multipleOf` return a 400 error. `minLength` and `maxLength`
  are accepted, but not enforced. `additionalProperties` must be `false`.
  https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules
- A map with free keys lists no keys, so "Claude can only return `{}` for it". The Python SDK sends a `dict` field that
  way. Use an array of items with a key and a value. (Same page.)
- The SDK helpers can carry the numeric rule for you. Most of them remove `minimum` from the schema that they send, write
  it into the field's description, and check the response against your original schema in your code, if the helper
  validates responses. Python's `client.messages.parse()` does validate.
  https://platform.claude.com/docs/en/build-with-claude/structured-outputs/sdk-helpers
- A required field with no value in the text: "Claude might make up a value". Keep the field required and allow `null`.
  (Troubleshooting page.)
- Limits on size. The schema rules page names one explicit limit: 256 strict tools in a request. For Claude 5.5 and
  earlier, the page on earlier models lists 20 strict tools, 24 optional parameters and 16 parameters with union types.
  Older notes, my own included, may give the second set as the rule for every model.

## Worked example

1. The text (made up): "Sample A-3 was dried at 393 K for 12 h. Nitrogen uptake was then measured at 77 K. The BET
   surface area is 1250 m2/g."
2. The bad reply in `record_gate.py`: `temperature_K` is -77. It is valid JSON and it has no shape errors. Zero kelvin is
   the lowest temperature, so -77 K cannot exist.
3. The gate asks four questions, in this order. Did the reply end normally? Does the shape fit? Is the value possible?
   Is the value in the source text? Six replies:

   | Reply | Result |
   |---|---|
   | cut off (`max_tokens`) | rejected at check 1 |
   | a missing field | rejected at check 2 |
   | -77 kelvin | rejected at check 3 |
   | 298 with a quote that is not in the text | rejected at check 4 |
   | the correct record, 77 K | accepted |
   | 393 K, the drying step | accepted, and wrong |

4. The sixth reply is the limit. 393 K is possible, it is in the text, and the quote is real. It answers another
   question. The quote "dried at 393 K for 12 h" shows it to a person who reads it.
5. `schema_lint.py` holds a few rules of the schema page and reads two schemas. First try: 3 findings. A `minLength` that
   is not enforced, an `exclusiveMinimum` that gives a 400 error, and a map without keys. Fixed: 0 findings. The numeric
   rule moved to the description and to the gate, and the map became an array.

## Edge cases

- The limits in `LIMITS` (0 to 2000 K, 0 to 10000 m2/g) are a choice for this example, not a standard.
- The quote check compares text exactly. A different space or a line break in the source rejects a correct record.
- The gate checks the number of one field, the temperature, against its quote. A real one needs a quote for each value.
- The value and the quote come from the same model. A quote is a pointer for a reader, not a proof.
- After a rejection: a cut-off reply needs a higher `max_tokens`. A value that is not in the text needs a person or a
  `null`, not only a second try. This is a conclusion from the pages above, not a quote.

## Quiz

1. The reply is valid JSON, and `stop_reason` is `max_tokens`. Parse it?
   Answer: no. The output might not match the schema, even if it happens to parse.
2. You add `minimum: 0` to a raw schema. What does the API do?
   Answer: it returns a 400 error. Check the number in your own code, or use an SDK helper that does.
3. A Pydantic field `flows: dict[str, float]` always comes back empty. Why?
   Answer: a map lists no keys, so only `{}` can come back. Use an array of items.
