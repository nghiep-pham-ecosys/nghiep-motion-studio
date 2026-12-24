<!-- Talk file of the narrated specialty explainer for the study lesson structured-outputs.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-30/structured-outputs.md --talk samples/specialty-2026-12-30/structured-outputs.talk.md -->
<!-- Thumbnail: "Valid JSON" / "-77 kelvin" -->
Title: Structured Outputs: Valid JSON Can Still Be Wrong
Job: en-2026-12-30-structured-outputs-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Structured outputs give you JSON that fits your schema. They don't tell you that the values are true. This reply has
  every field and the right types, and a temperature of -77 kelvin, which can't exist.
Bullets:
- What a JSON schema covers in Claude's structured outputs, and what it doesn't
- Six made-up replies through four checks, in Python, offline
- A minimum in the schema returns a 400 error, and a map comes back empty
- A wrong record that passes all four checks
- Which limits changed after Claude 5.5
SummaryVI: Structured outputs giúp LLM trả về JSON đúng khuôn, nhưng không bảo đảm giá trị là đúng. Trong ví dụ giả định này,
  JSON hợp lệ, đủ field, mà nhiệt độ lại là -77 kelvin. Video cho sáu câu trả lời đi qua bốn bước kiểm bằng Python chạy
  offline, chỉ ra hai bẫy của schema (minimum gây lỗi 400, map chỉ trả về rỗng), và một bản ghi sai vẫn lọt qua cả bốn bước.
Sources:
- Structured outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- Schema rules: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules
- Troubleshooting: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting
- SDK helpers: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/sdk-helpers
- Claude 5.5 and earlier: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models

## Minus 77 kelvin
Short: Valid JSON, and a temperature that can't exist | Every field is there and every type fits, but the value is impossible. | Đủ field, đúng kiểu, nhưng giá trị thì không thể có.
[output record_gate.expected 1-7 hl 3-3 | record_gate.py: a made-up reply]
Host: This JSON is valid. Every field is there, and every type is right.
Host: And it's wrong. The temperature is minus 77 kelvin.
Host: Nothing can be colder than zero kelvin.
Host: The shape check had no problem with it. Look at the last line.
Host: Shape errors: none.
Host: So a schema checks the shape. Your own code has to check the value.
[points The text behind it, made up | Sample A-3 was dried at 393 K for 12 h | Nitrogen uptake was then measured at 77 K | The BET surface area is 1250 m2/g | source record_gate.py, line 6]
Host: Here is the text that the model had to read. I made it up.
Host: A sample was dried, and then measured at 77 kelvin.
Host: The task: give me the sample, the temperature, the area, and a quote.
Host: No API is called in this video. The replies are written by hand.
Host: That way, you can run the same script and see the same result.

## What the schema gives you
[points Structured outputs in the Claude API | JSON outputs: output_config.format, for the answer | Strict tool use: strict true, for tool names and inputs | Both use the same schema rules | source Claude docs, structured outputs]
Host: First, the good part. What does a schema do for you?
Host: You send a JSON schema with your request.
Host: There are two places for it. One is the answer itself.
Host: The other is the input of a tool. That's called strict tool use.
[points What the schema covers | The answer is JSON | The listed fields, and no others | The types: string, number, list | A fixed list of values, an enum | source Claude docs, schema rules]
Host: The answer then comes back as JSON, with your fields and your types.
Host: And an enum gives you one value from a fixed list.
Host: On models later than Claude 5.5, that value matches your list exactly.
Host: On 5.5 and earlier, a capital letter can differ.
Host: So there, compare without looking at capitals.
[points Not a promise without exceptions | end_turn: parse the JSON | max_tokens: it can be cut off | refusal: the message comes before the schema | schema_enforcement_failed: on models later than Claude 5.5 | source Claude docs, troubleshooting]
Host: But the docs don't promise that it always works.
Host: In rare cases, a response might not match your schema.
Host: So before you parse anything, look at the stop reason.
Host: End turn: parse it. Max tokens: the JSON can be cut off.
Host: After a refusal, the message comes before your schema.
Host: And models later than Claude 5.5 have a stop reason for a failed schema.
Host: For a strict tool, the one you want is tool use.

## Two traps inside the schema
[code schema_lint.py 30-32 hl 31-32 | schema_lint.py: a first try]
Host: Now, can't we just put the limit into the schema?
Host: Here is a first try. The temperature has to be above zero.
Host: The name needs at least one character.
Host: And uptake is a map, from any gas to a number. It lists no keys.
[output schema_lint.expected 1-4 hl 3-4 | schema_lint.py: three findings]
Host: This small script knows a few rules from the docs page. It doesn't call the API.
Host: It has three findings. Let's start with the loud one.
Host: A numeric limit, such as minimum, returns a 400 error.
Host: That one is easy. You see it on the first request.
Host: The other two are silent.
Host: The API accepts a minimum length, but it doesn't enforce it.
Host: And the map is the nasty one. No keys are listed.
Host: So only an empty object can come back. Every time, and with no error.
Host: In Python, a dict field in your Pydantic model does exactly this.
[code schema_lint.py 33-36 hl 35-36 | schema_lint.py: the fixed schema]
Host: Here is the fix. The map becomes a list of items.
Host: Each item has two known fields: the gas, and the amount.
Host: And the limit moves into the description, where the model can read it.
Host: But a description is only a hint. Something still has to check the number.
[points What most SDK helpers do | Take minimum out of the schema | Write it into the description | If the helper validates: check the response against your original schema | In Python: client.messages.parse | source Claude docs, SDK helpers]
Host: Good news: the SDK helpers can do part of this for you.
Host: Most of them take the limit out, and write it into the description.
Host: And Python's parse method checks the answer against your original rule.
Host: So with a rule of your own, the helper would catch minus 77.
Host: It runs on your side. The API didn't check it.
Host: And somebody has to write that rule first.

## Four questions for one record
[code record_gate.py 26-41 hl 28-28,31-31,34-34,37-37 | record_gate.py: four checks]
Host: Now let's write our own gate. It asks four questions, in this order.
Host: One: did the reply end normally? If not, don't parse it.
Host: Two: does the shape fit? Here I check it again, because it's cheap.
Host: Three: is the value possible? The limits are my choice for this example.
Host: Four: is it in the source text?
Host: For that, the record has one more field, called evidence. It holds a quote.
Host: The quote has to be in the text, and the number has to be in the quote.
[output record_gate.expected 9-12 hl 11-12 | record_gate.py: four replies that are rejected]
Host: Here are the first four replies. Each one fails at another question.
Host: The first is cut off, so nobody parses it.
Host: The second has lost a field. That's the job of the schema.
Host: The third is our minus 77. Shape fine, value impossible.
Host: The fourth is more dangerous. It says 298 kelvin.
Host: That's about room temperature. Nothing looks wrong with it.
Host: But the text never says 298, and the quote isn't there either.
[points Why does a model make up a value? | The field is required | The text has no value for it | So allow null, and keep the field required | source Claude docs, troubleshooting]
Host: The docs name one reason for that.
Host: The field is required, but the text has no value for it.
Host: Then the model might make one up.
Host: So keep the field required, and allow null. Give it a way to say: not there.

## The record that gets through
Short: This wrong record passes all four checks | The number is real, the quote is real, and it answers another question. | Con số có thật, câu trích có thật, nhưng trả lời cho câu hỏi khác.
[output record_gate.expected 13-14 hl 14-14 | record_gate.py: two records that are accepted]
Host: Two replies pass. The first one is correct: 77 kelvin.
Host: And the second one is wrong.
Host: 393 kelvin is a possible temperature. It is in the text.
Host: The quote is real, word for word. All four checks say yes.
Host: But that's the drying step. We asked for the measurement.
[flow What each check can know | ending -> shape -> value -> source text -> meaning: a person]
Host: No check in this script knows the difference.
Host: Each check removes one kind of mistake. Meaning is not one of them.
Host: But look at what the quote gives you: "dried at 393 K".
Host: A person who reads that line sees the mistake in a second.
Host: So the quote isn't a proof. The same model wrote it.
Host: It's a pointer. It makes the human check fast.

## Which limits are current
[points Limits per request, read on 24 December | Schema rules page: 256 strict tools | Claude 5.5 and earlier: 20 strict tools | Claude 5.5 and earlier: 24 optional parameters | Claude 5.5 and earlier: 16 parameters with union types | source Claude docs, schema rules and earlier models]
Host: One warning about limits that you find in notes. Mine gave the older ones.
Host: They said: 20 strict tools, 24 optional parameters, 16 unions.
Host: On 24 December, those limits were on the page for Claude 5.5 and earlier.
Host: The schema rules page names only one explicit limit: 256 strict tools.
Host: A schema can still be too complex to compile. Then you get a 400 error.
Host: So before you design around a limit, check your model, and open the page again.

## Shape first, then truth
Short: A schema is not a fact check | Let the API handle the shape, and let your code check the value and the source. | Để API lo khuôn dạng, còn code của bạn kiểm giá trị và nguồn.
[points My view | Let the API handle the shape | Always add a value check after the schema | Keep a quote next to each value | The limit: toys and docs, no real model was measured | source my own view]
Host: So here is where I stand.
Host: Let the API handle the shape. That's what it's good at.
Host: Then always add a value check after the schema.
Host: One line for each number: what's possible, and what isn't.
Host: And keep a quote next to each value, for the person who checks it.
Host: One caveat. I have the docs and a small script, nothing more.
Host: How often a real model makes these mistakes was not measured.
[points Quick check | A Pydantic field: flows, a dict of gas to number | The answer always has an empty flows | No error at all | Why? A map lists no keys. Use a list of items.]
Host: Before you go, a small puzzle. Your model has a field called flows. It's a dict.
Host: It always comes back empty, with no error. Why?
Host: A map lists no keys, so there's nothing that the model may fill in.
Host: Use a list of items instead.
Host: Both scripts are in the description, next to the fact check.
