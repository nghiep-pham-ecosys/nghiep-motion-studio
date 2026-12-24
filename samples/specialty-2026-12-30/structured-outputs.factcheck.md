# Fact check: Structured Outputs: Valid JSON Can Still Be Wrong

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-30
Narration: e2a9c9aa43ac
Re-checked: 2026-12-24 a second Claude Code agent, not the writer (every claim and the whole narration, against the sources opened the same day; examples rerun)

Draft of 2026-12-24. A ticked line was compared with its source on 2026-12-24. The opinions, and the
lines without a source that says them as written, were ticked the same day, after the approval of Nghiep.

Source: the study lesson structured-outputs.md (study notes of 23 December, corrected against the documentation). The
video is narrated by the cloned voice of the author. Every documentation page below was opened on 2026-12-24, and the quotes are
from that day. The base address of the five pages is https://platform.claude.com/docs/en/build-with-claude/structured-outputs.

How it is new: the video of 2026-12-08 was about units in a tool schema. This one is about the reply: when to parse it, and
how to check its values.

Read these first:

- No API was called. The text, the six replies and the limits are made up, and the video says so. `schema_lint.py` holds
  a few rules copied from the docs page; it is not the validator of the API.
- The study notes were partly out of date. They give 20 strict tools, 24 optional parameters and 16 unions as the limits.
  The page read on 2026-12-24 gives these for Claude 5.5 and earlier only. They also say that minLength returns a 400
  error; the page says that it is accepted and not enforced. The video follows the page.
- "Nothing can be colder than zero kelvin" is the everyday statement. Some special systems in physics are described with
  a negative absolute temperature, but they are hotter, not colder, and it has nothing to do with a gas uptake test.
- "The shape check had no problem with it" is about shape_errors() in record_gate.py, not about a run of the API.
- "The helper would catch minus 77" is a conclusion from the SDK page. It was not run.
- The "298" reply fails on the quote. With a quote that is in the text, the number check would reject it.

- [x] Output cards: record_gate.expected lines 1-7, 9-12 and 13-14, and schema_lint.expected lines 1-4, equal a fresh run - source: record_gate.expected:1, schema_lint.expected:1
- [x] Code cards: schema_lint.py lines 30-36 and record_gate.py lines 26-41, shown unchanged - source: schema_lint.py:30, record_gate.py:26
- [x] The made-up text: dried at 393 K for 12 h, uptake measured at 77 K, area 1250 m2/g - source: record_gate.py:6-7
- [x] The first reply is valid JSON, has every field and no shape error, and says -77 - source: record_gate.expected:1-7
- [x] By hand, zero kelvin is the lowest temperature - source: https://en.wikipedia.org/wiki/Absolute_zero ("Lowest theoretical temperature", 2026-12-24)
- [x] JSON outputs use output_config.format; strict tool use is `strict: true` on a tool, for tool names and inputs; both share the schema rules - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs ("to guarantee schema validation on tool names and inputs") and https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("share these limitations")
- [x] The listed fields and no others: additionalProperties must be false - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("Claude can only return the keys you list")
- [x] Enum values match exactly on models later than Claude 5.5; on 5.5 and earlier the capitalization can differ, so compare case-insensitively - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("which the output matches exactly") and https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models ("Compare enum values case-insensitively")
- [x] In rare cases a response might not match the schema - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs (the same sentence)
- [x] Parse JSON only at end_turn, a strict tool's input only at tool_use; max_tokens can cut the JSON off; a refusal takes precedence over the schema - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting ("Parse JSON output only when `stop_reason` is `end_turn`"; "the refusal message takes precedence over schema constraints")
- [x] schema_enforcement_failed exists on models later than Claude 5.5 - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models ("These models don't return `schema_enforcement_failed`")
- [x] A numeric limit such as minimum returns a 400 error; the script treats exclusiveMinimum the same way, which is a reading of the page and was not tried - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("Numerical constraints (such as `minimum`, `maximum`, `multipleOf`)"; the page does not name exclusiveMinimum)
- [x] minLength is accepted and not enforced - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("The API accepts `minLength` and `maxLength` but doesn't enforce them")
- [x] A map lists no keys, so only {} can come back; the API accepts the schema; a Python dict field is sent that way; the fix is an array of items - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("The API accepts an object with empty or missing `properties`, but Claude can only return `{}` for it"; "The SDK sends a `dict` or `z.record()` field as an object with empty `properties`")
- [x] Most SDK helpers remove minimum, write it into the description and, if the helper validates, check the response against the original schema - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/sdk-helpers ("Remove unsupported constraints"; "Validate responses against your original schema and all its constraints, if the helper validates responses")
- [x] Python's client.messages.parse validates the response on your side - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs ("validates the response, and returns the parsed model in `parsed_output`")
- [x] The four checks and the six results: 4 rejected at checks 1 to 4, 77 K accepted, 393 K accepted although it is the drying step - source: record_gate.expected:9-14
- [x] By hand, 298 K is about room temperature - source: arithmetic: 298 - 273.15 = 24.85 °C
- [x] A required field with no value in the text can lead to a made-up value; keep it required and allow null - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting ("Keep the property required, and allow `null` if your input might lack a value for it. Otherwise, Claude might make up a value")
- [x] Limits on 24 December: 256 strict tools is the only explicit limit on the schema rules page - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("The only explicit limit is 256 tools with `strict: true` in each request"; read it again just before publishing)
- [x] For Claude 5.5 and earlier: 20 strict tools, 24 optional parameters, 16 parameters with union types - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models (table "Complexity limits"; read it again just before publishing)
- [x] A schema that is too complex to compile returns a 400 error - source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules ("returns a 400 error with the message `Schema is too complex for compilation.`")
- [x] "Mine gave the older ones": the study notes give 20, 24 and 16 as the general limits - source: the study notes of 23 December, part A
- [x] Opinion of the author: let the API handle the shape, always add a value check after the schema, and keep a quote next to each value - source: the study notes of 23 December say that code must still check the values ("only my own code stops a negative temperature") and that an evidence field helps the person who checks; Claude Code wrote the notes for the author. Approved by Nghiep on 2026-12-24
- [x] The limits: the quote is written by the same model and is no proof; how often a real model makes these mistakes was not measured - source: structured-outputs.md, "Edge cases"
