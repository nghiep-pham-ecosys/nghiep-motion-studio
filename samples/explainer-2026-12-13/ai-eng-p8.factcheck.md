# Fact check: Lab to Prod: a tool said ok: true with NaN inside

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-14
Narration: db15f1fb1c01

Source: the lab-to-prod post 2026-12-14-ai-eng-p8 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-14-ai-eng-p8/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-11; narrated by the owner's clone; the post goes out on
14/12, so its blog link answers from then): nothing is ticked, so the gate's fact check fails until a person checks
each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the lab-to-prod copy at 5cb6200
(x.md and the post's own Short left out). The lines marked "by hand" hold a claim the number guard cannot see (no
digits, numbers said in words, or a number the guard matched to a line with another meaning).

Checked by the lane on 2026-12-11: `python3 nan_result.py` prints exactly `nan_result.expected`; process-sim-lab pull
request 39 (merge commit 1bc957d) was read with `gh pr view 39` and `git show 1bc957d` (the runner's
`_non_finite_path`, the model_error message "the result is not finite at ...; the inputs are outside the range the
model can compute", the schema's OverflowError catch "must be a number that fits in a float (about 1.8e308 at
most)", and the tests `test_non_finite_result_is_a_model_error` and `test_huge_integer_is_invalid_input`); the W51 fact
check in lab-to-prod (content/2026-W51/fact-check.md) ran the library before and after the fix; RFC 8259 section 6
and the Python json docs were fetched. The part 5 correction says 10 tools, not 9, and the video says the same.

- [x] The work behind the post: psl-runner-overflow in process-sim-lab, merged 2026-12-04 (pull request 39): the runner returns a structured error instead of crashing or passing bad numbers; an integer too large for a float is an input issue with its path; a NaN or infinity anywhere in a result becomes a model error rather than ok - source: work.yaml (psl-runner-overflow) and https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/39
- [x] Code card: nan_result.py lines 18-21 (the toy reactor), shown unchanged - source: nan_result.py:18
- [x] Output card: nan_result.expected line 1 (`result: {'space_time': inf, 'damkohler': nan, 'conversion': nan}`) equals a fresh run of its script - source: nan_result.expected:1
- [x] Output card: nan_result.expected line 2 (json.dumps with Infinity and NaN) equals a fresh run - source: nan_result.expected:2
- [x] Output card: nan_result.expected line 3 (`allow_nan=False: Out of range float values are not JSON compliant: inf`) equals a fresh run - source: nan_result.expected:3
- [x] Code card: nan_result.py lines 24-32 (check(), a stand-in for the runner's new check), shown unchanged - source: nan_result.py:24 and nan_result.py:8-9 ("a small stand-in for the runner's new check (_non_finite_path in agent/runner.py)")
- [x] Output card: nan_result.expected line 4 (`first non-finite value at: $.space_time`) equals a fresh run - source: nan_result.expected:4
- [x] Code card: nan_result.py lines 43-46 (math.isfinite(10**400)), shown unchanged - source: nan_result.py:43
- [x] Output card: nan_result.expected line 5 (`math.isfinite(10**400): int too large to convert to float`) equals a fresh run - source: nan_result.expected:5
- [x] "It is part 8 of my AI Engineering notes." - source: post.md:50 ("Part 8 of my AI Engineering notes.") and the front matter (part: 8)
- [x] By hand, intro: the card is a table from a toy example; three inputs each pass the schema; tau, the space time, comes out as infinity; the Damköhler number is zero times infinity, NaN; the old runner still answered ok: true; headline "No exception, still wrong" - source: post.md front matter (card rows and headline; "lesson: Check every number is finite. Toy example.") and image.png
- [x] By hand, the runner: process-sim-lab is the author's process simulation library; the runner sits between a model and it, validates each call against a schema, runs it, and returns ok: true with the result or a typed error - source: post.md:30 ("The runner sits between a model and process-sim-lab, my process simulation library. It validates each call, runs it, and returns ok: true with the result, or a typed error.")
- [x] By hand, "A typed error tells the model what went wrong, and where. So the model can read it and try again." and the slide "The rule it followed: no exception, ok: true; an exception, a typed error" - source: post.md:28 ("Returning ok: true because the tool raised no exception") and the runner's errors (type, message and path, pull request 39 diff context); a simplified statement of the design: before the fix an OverflowError in the validator was not caught (post.md:40)
- [x] The test input: a stirred tank, first order, k = 0 1/s, V = 1e308 m3, Q = 1e-300 m3/s; each value passes the schema - source: post.md:32 and nan_result.py:3-5 ("an isothermal CSTR, first-order A -> B, with k = 0 1/s, V = 1e308 m3 and Q = 1e-300 m3/s. Each value passes a schema")
- [x] By hand, numbers said in words: "ten to the power three hundred and eight cubic metres" (V = 1e308 m3) and "ten to the power minus three hundred cubic metres per second" (Q = 1e-300 m3/s) - source: post.md:32
- [x] The schema asks for k at least 0, V greater than 0 and Q greater than 0 (the panel) - source: nan_result.py:5 ("a schema that asks for k >= 0, V > 0 and Q > 0")
- [x] By hand, the toy script copies the reactor's arithmetic: tau = volume / flow, Da = k * tau, conversion = Da / (1 + Da) - source: nan_result.py:18-21 and nan_result.py:1-6 ("Toy example"; the inputs come from the PR 39 test)
- [x] By hand, "The volume is already near the largest float." - source: Python's largest float is about 1.8e308 (`sys.float_info.max` = 1.7976931348623157e+308, run 2026-12-11; pull request 39's schema message "about 1.8e308 at most")
- [x] By hand, V / Q overflows to infinity, 0 * inf is NaN and so is the conversion, and Python raises nothing - source: post.md:34-38 ("tau = V / Q = inf (overflow)"; "Da = k * tau = 0 * inf = NaN"; "conversion = NaN"; "No exception anywhere") and nan_result.expected:1
- [x] "0 * inf: NaN, no error" and "NaN / (1 + NaN): NaN, no error" (the panel; the guard matched 0 and 1 to other lines) - source: post.md:34-38 and nan_result.py:21
- [x] By hand, "So the old runner followed its rule, and answered ok: true." - source: post.md:28 and the W51 fact check (library run at the parent of 1bc957d: `ok` is True)
- [x] By hand, why the schema could not catch it: the schema checks each value on its own, the trouble is in the combination V / Q, the result is where the problem shows up - source: post.md:32 ("Each value passes the schema. Then: tau = V / Q = inf") and nan_result.py:5; the "many operations" sentence is the narrator's reasoning (the runner has 10 tools, post.md:44)
- [x] By hand, Python's json.dumps writes NaN and Infinity by default - source: post.md:38 and https://docs.python.org/3/library/json.html ("If True (the default), their JavaScript equivalents (NaN, Infinity, -Infinity) are used")
- [x] RFC 8259, the JSON standard, does not permit Infinity and NaN, so a strict parser can reject the whole reply - source: post.md:38 and post.md:80 (telegram: "RFC 8259 does not permit them"); https://www.rfc-editor.org/rfc/rfc8259 section 6 ("Numeric values that cannot be represented in the grammar below (such as Infinity and NaN) are not permitted.")
- [x] By hand, with allow_nan set to False json.dumps refuses: "Out of range float values are not JSON compliant" - source: nan_result.expected:3 and nan_result.py:38-41
- [x] The fix is in pull request 39 of process-sim-lab and has two parts - source: post.md:40 ("The fix in pull request 39 has two parts.")
- [x] By hand, part one: the runner walks the result and returns a model_error with the path of the first NaN or infinity - source: post.md:40 and the PR 39 diff (`_non_finite_path`: "Path of the first NaN or infinity inside a result")
- [x] By hand, the stand-in check: starts at "$", the root; a float is fine if finite, else its path; a dictionary is walked key by key; the first bad number wins; on the toy result it points at the space time - source: nan_result.py:24-32 and nan_result.expected:4
- [x] By hand, "The inputs were valid, but the reactor model cannot compute them." - source: the PR 39 diff (model_error message "the inputs are outside the range the model can compute")
- [x] By hand, what the model sees: before, ok: true with NaN and infinity inside; after, ok: false with type model_error, a message that names where the result stopped being finite and says the inputs are outside what the reactor model can compute; no NaN left, so the reply is valid JSON - source: nan_result.expected:2 (before), the PR 39 diff (`_error(name, MODEL_ERROR, f"the result is not finite at {bad}; the inputs are outside the range the model can compute")`, `_error` returns `"ok": False`) and the PR text ("`json.dumps(allow_nan=False)` works"); "An AI model reading that can change its inputs, or tell the user why" is the narrator's reasoning, not tested (post.md:42)
- [x] Part two: a volume sent as an integer with 400 digits is too long for a float; the finiteness check needs a float and raises OverflowError "int too large to convert to float"; this crashed the validator; now it is invalid_input at $.volume - source: post.md:40 ("an integer too long for a float, such as a 400-digit volume, no longer crashes the validator with OverflowError. It is invalid_input at $.volume"), nan_result.expected:5 and the PR 39 diff (schemas.py: `math.isfinite(instance)` inside `try ... except OverflowError`)
- [x] The merged work panel: process-sim-lab pull request 39, merged 2026-12-04 ("the fourth of December" in the voice); an integer too large for a float is an input issue with its path; a NaN or infinity in a result is a model error, not ok - source: work.yaml (psl-runner-overflow) (merged 2026-12-04 in Asia/Ho_Chi_Minh; GitHub shows 2026-12-03T23:50:24Z)
- [x] Not tested: how a model reacts to these errors; that needs a test with a real model - source: post.md:42 ("What I have not tested: how a model reacts to these errors.") and the W51 fact check (no model call in PR 39)
- [x] A correction to part 5: when it went out, the runner had 10 tools, not 9; it is the same runner, so the correction is one line in this post - source: post.md:44 ("A correction to part 5: when it went out, the runner had 10 tools, not 9.") and the W51 fact check (`len(TOOL_SCHEMAS)` = 10 at 1bc957d; "The part-5 correction stays in this post as one line (it is the same runner)")
- [x] The lesson: no exception is not the same as a correct answer; before you return ok: true, check that every number in the result is finite; return an error with the path; keep the reply valid JSON - source: post.md:46 ("before you return ok: true, check that every number in the result is finite") and post.md:38-40
- [x] Recap: three valid inputs k = 0, V = 1e308, Q = 1e-300; tau overflows to inf; 0 * inf = NaN; the old runner said ok: true; now model_error with the path; a 400-digit integer is invalid_input at $.volume - source: post.md:32-40
- [x] By hand, the closing question "how do your tools report a result that finished, but is nonsense?" - source: post.md:48
