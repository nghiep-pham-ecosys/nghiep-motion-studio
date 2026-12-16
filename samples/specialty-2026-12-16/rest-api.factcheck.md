# Fact check: REST API design explained: safe retries, status codes and lost updates

Reviewed-by: Nghiep Pham (approved 2026-12-16; the script was checked against its sources by independent agents the same day, and the errors they confirmed were fixed before the final render)
Date: 2026-12-16
Narration: 691632434654

Source: the study lesson rest-api.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

Note from the draft, before the review above (written by the lane on 2026-12-16; narrated by the owner's clone): nothing is ticked, so
the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
The lesson file is an English copy, in our own words, of the study-book section "19/12 (T7) — Nền Architect — bài 1:
HTTP và thiết kế REST API" (the video is made on 2026-12-16, so the file is dated 2026-12-16), with nothing personal.
Every HTTP claim was checked on 2026-12-16 against the RFC text (plain text from rfc-editor.org), the IETF draft page,
or the product page named on the line. The examples are made up (Acme Shop, Example Co).

Corrected from the study book (please read these first):

- 403: the book says "authenticated, but no permission". RFC 9110 says only that the server understood the request and
  refuses it, and that the reason can have nothing to do with the credentials. The lesson says "understood, but refused".
- Idempotency-Key: the book says the server stores the result and returns the old result. Version 09 of the draft (21
  November 2026) asks only for "a response consistent with the request being completed", plus 409 while the first one
  runs and 422 for the same key with another payload. Returning the saved answer is what Stripe's API v1 does, and the
  lesson file says so.
- 202: the book puts the status link in a `Location` header. RFC 9110 defines Location for 201 and 3xx; for 202 it says
  that the content ought to point to a status monitor. The lesson says "a link".
- 429 and 503: `Retry-After` is optional (MAY) in both, so "carry" became "can carry".
- 412: the server must not perform the method, and it MAY answer 412 (or 2xx when the change is already there), so the
  video says "it can answer with a 412".

Dropped, because no cited source states it: "a 4xx sent again unchanged always fails, except 408 and 429", "retry 5xx
with backoff", "many payment APIs use it" (now: the draft lists Stripe and Adyen), and API versioning in the path or a
header. Added: TRACE in the list of safe methods (lesson file only), the 409 and 422 of the Idempotency-Key draft, the
PUT answers 201 and then 200 or 204, and the PostgreSQL note on OFFSET.

The quiz in the video has 5 of the 8 questions in the lesson file. The names Ann and Ben, the 50 rows, the 20 seconds
and the stock numbers are invented for the examples.

- [x] "This is lesson 1 of my notes on backend architecture." - source: rest-api.md:3
- [x] By hand, "The HTTP facts were checked against the standard, RFC 9110"; the other sources are on the cards (RFC 5789, 6585 and 9457, the IETF draft, the PostgreSQL docs) and in the description (also RFC 8288, Stripe and Adyen) - source: this file, checked on 2026-12-16
- [x] By hand, safe means, in essence, read-only: the client asks for no change; get, head and options requests are safe - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.1 ("essentially read-only; i.e., the client does not request, and does not expect, any state change")
- [x] By hand, idempotent: many identical requests have the same intended effect as one; every safe method is idempotent, and so are PUT and DELETE - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2 ("PUT, DELETE, and safe request methods are idempotent")
- [x] By hand, PUT says "the thing at this URL should look like this" - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.4 ("the state of the target resource be created or replaced with the state defined by the representation enclosed")
- [x] By hand, POST is neither safe nor idempotent, and can create something new each time - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.3 ("Creating a new resource that has yet to be identified by the origin server") and section 9.2.2 (POST is not in the list)
- [x] By hand, PATCH changes a part; by definition it is neither, but one can write an idempotent PATCH - source: https://www.rfc-editor.org/rfc/rfc5789.html#section-2 ("PATCH is neither safe nor idempotent"; "can be issued in such a way as to be idempotent")
- [x] A first DELETE answers 204 and a second one 404, and DELETE is still idempotent: the word is about the effect, not the answer - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2 ("the same intended effect, even if the original request succeeded, though the response might differ") and section 9.3.5 (204 after a DELETE); the 404 is an example
- [x] By hand, after a lost response the client does not know if the order exists; an idempotent request can be sent again automatically, for exactly this reason - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2 ("the request can be repeated automatically if a communication failure occurs before the client is able to read the server's response")
- [x] By hand, a client should not retry a POST automatically, unless it knows that a repeat is harmless or that the first request was never applied - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2 ("SHOULD NOT automatically retry a request with a non-idempotent method unless it has some means to know that the request semantics are actually idempotent ... or some means to detect that the original request was never applied")
- [x] By hand, Idempotency-Key: one unique key for each operation, for example a UUID, and the same key on a retry; a server that supports it recognises the key - source: https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/ (version 09: "a unique value generated by the client which the resource uses to recognize subsequent retries of the same request"; "It is RECOMMENDED that a UUID ... be used")
- [x] By hand, it is a draft of the IETF, not a finished standard - source: https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/ ("Active Internet-Draft (httpapi WG)", version 09, 21 November 2026, read on 2026-12-16; check it again before the video goes public)
- [x] What the server should do: after a finished request the retry should get an answer that matches it, 409 while the first one runs, 422 for the same key with different content - source: https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/ (sections 2.6 and 2.7, all SHOULD)
- [x] By hand, Stripe and Adyen have a header with this name - source: https://docs.stripe.com/api/idempotent_requests and https://docs.adyen.com/development-resources/api-idempotency/ ("send a request with the idempotency-key:<key> in the header"), both also listed in section 4 of the draft
- [x] The other way: PUT with the client's own order number; the first PUT answers 201, a repeat answers 200 or 204, still one order - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.4 ("MUST inform the user agent by sending a 201 (Created) response"; "MUST send either a 200 (OK) or a 204 (No Content)")
- [x] The first digit: 2 success, 3 redirection, 4 client error, 5 server error - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15
- [x] 200 worked; 201 ("two oh one" in the voice) created something new, and after a POST the Location header should point to it - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.2 and section 9.3.3 ("SHOULD send a 201 (Created) response containing a Location header field"); "learn these 4 codes" is the narrator's choice
- [x] 202 ("two oh two" in the voice) is accepted but not finished, and the answer should point to a place to check the status - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3 ("the processing has not been completed"; "ought to ... point to (or embed) a status monitor")
- [x] 204 ("two oh four" in the voice) worked, and there is no content to send - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.5
- [x] 401 is called Unauthorized but is about authentication: the request has no valid credentials ("who are you?" is the narrator's picture) - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2 ("it lacks valid authentication credentials for the target resource")
- [x] 403: the server understood the request, and the answer is no - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4 ("understood the request but refuses to fulfill it")
- [x] 400: broken JSON (broken syntax) - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.1 ("malformed request syntax")
- [x] 422: correct JSON with a quantity of minus 2 - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.21 ("the syntax of the request content is correct, but it was unable to process the contained instructions"); the quantity is an example
- [x] Some APIs use 400 for both, which is fine if they are consistent - source: rest-api.md (a convention from the study notes, not a rule of HTTP)
- [x] 429 is too many requests and can carry Retry-After - source: https://www.rfc-editor.org/rfc/rfc6585.html#section-4 ("MAY include a Retry-After header")
- [x] 503 is unavailable, probably for some time only, and can carry Retry-After, which says how long to wait - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.4 ("will likely be alleviated after some delay"; "MAY send a Retry-After header field") and section 10.2.3
- [x] Problem Details, RFC 9457: a JSON object with up to 5 standard members (type, title, status, detail, instance); the type is a URI that names the problem; an API can add its own members - source: https://www.rfc-editor.org/rfc/rfc9457.html#section-3 (sections 3.1.1 to 3.1.5 and 3.2; "can have the following members", so "up to 5")
- [x] The program should look at the type and not parse the detail - source: https://www.rfc-editor.org/rfc/rfc9457.html#section-3.1 ("Consumers MUST use the \"type\" URI ... as the problem type's primary identifier"; "Consumers SHOULD NOT parse the \"detail\" member")
- [x] The example error: 409, SKU ACME-42 has 3 units, the order asks for 5 - source: rest-api.md (made up)
- [x] By hand, a lost update: the second save overwrites the first one, and nobody gets an error - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1 ("to prevent accidental overwrites ... the \"lost update\" problem"); Ann and Ben are made up
- [x] By hand, the ETag is a label for this version of the resource, sent back in If-Match - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-8.8.3 ("An entity tag is an opaque validator for differentiating between multiple representations of the same resource")
- [x] If the order has changed, the server must not apply the change and can answer 412 - source: https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1 ("MUST NOT perform the requested method if the condition evaluates to false"; "MAY indicate ... 412 (Precondition Failed)")
- [x] Offset: skip 50 rows; a new order at the top shifts the rows, so one is seen twice - source: rest-api.md (reasoning about the order of rows; 50 is an example)
- [x] By hand, PostgreSQL still computes the skipped rows, so a large offset might be inefficient - source: https://www.postgresql.org/docs/current/queries-limit.html ("The rows skipped by an OFFSET clause still have to be computed inside the server; therefore a large OFFSET might be inefficient.")
- [x] By hand, a cursor continues after a row, so a new order at the top does not move the next page - source: rest-api.md (reasoning)
- [x] By hand, the link to the next page can be in the body or in a Link header - source: https://www.rfc-editor.org/rfc/rfc8288.html#section-3 and https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api (the header with rel="next")
- [x] The endpoints of the worked example and their codes (201 with Location or 202 if it takes time, 200, 200 with a next link, 200 or 202) - source: rest-api.md (self-written design; the codes as in RFC 9110 above)
- [x] The four problems: a retry with the same key; 20 seconds, so 202 and a status link; two edits, the second gets 412; no postal code, 422 with a detail that names the field - source: rest-api.md (self-written; the codes as in the lines above)
- [x] The traps: the second DELETE gives 404 and is still idempotent; a timeout is not proof of a failure; a new key is a new operation; 401 means that valid credentials are missing, 403 means that the server understood but refuses; 202 does not mean that the work is done - source: https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/ ("Requests that carry different idempotency keys are distinct requests and are each processed") and the RFC 9110 sections above; for 202: "might or might not eventually be acted upon"
- [x] The quiz: the same key, if the server supports it; 401, valid credentials are missing, and 403, the server refuses; 422, or 400 if the API always uses that; 503 with Retry-After 30 means wait 30 seconds; ETag and If-Match - source: rest-api.md (quiz 6, 2, 3, 4, 5) and https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3 ("a number of seconds to delay after receiving the response")
- [x] The recap repeats the claims above: 201, 202, 401, 403, Problem Details, ETag with If-Match, and, for a safe retry, a POST with a key or a PUT to a known URL - source: the lines above
