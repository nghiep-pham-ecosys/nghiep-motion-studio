<!-- Talk file of the narrated specialty explainer for the study lesson rest-api.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-16/rest-api.md --talk samples/specialty-2026-12-16/rest-api.talk.md -->
Title: REST API design explained: safe retries, status codes and lost updates
Job: en-2026-12-16-rest-api-explainer
Lang: en
Narrator: Nghiep | @host
Hook: A POST times out, the client sends it again, and now the shop can have two orders. These are my study notes on the HTTP
  rules that decide when a retry is safe, checked against RFC 9110.
Bullets:
- Safe and idempotent: what GET, PUT, DELETE, POST and PATCH promise
- The lost response, and the Idempotency-Key header (an IETF draft, not an RFC yet)
- Status codes that people mix up: 201 and 202, 401 and 403, 400 and 422
- Problem Details (RFC 9457), and ETag with If-Match against lost updates
- A worked example, an order API for a made-up shop, then the traps and a quiz
SummaryVI: Ghi chú học kiến trúc backend, bài 1: HTTP và thiết kế REST API. PUT và DELETE gửi lại được, POST gửi lại có
  thể tạo hai đơn hàng. Video nói về Idempotency-Key, các mã 201, 202, 401, 403, 409, 412 và 422, Problem Details, và
  cách ETag với If-Match chặn việc người sửa sau đè người sửa trước. Cuối video có ví dụ và câu hỏi ôn.
Sources:
- HTTP Semantics (RFC 9110): https://www.rfc-editor.org/rfc/rfc9110.html
- PATCH (RFC 5789): https://www.rfc-editor.org/rfc/rfc5789.html
- Status code 429 (RFC 6585): https://www.rfc-editor.org/rfc/rfc6585.html
- Problem Details (RFC 9457): https://www.rfc-editor.org/rfc/rfc9457.html
- Web Linking (RFC 8288): https://www.rfc-editor.org/rfc/rfc8288.html
- The Idempotency-Key draft: https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- Stripe, idempotent requests: https://docs.stripe.com/api/idempotent_requests
- Adyen, API idempotency: https://docs.adyen.com/development-resources/api-idempotency/
- PostgreSQL, LIMIT and OFFSET: https://www.postgresql.org/docs/current/queries-limit.html

## Intro
Short: No answer from the server. Send it again? | The server saved the order, but the answer never came back: the question behind safe retries. | Server đã lưu đơn nhưng câu trả lời bị mất: có nên gửi lại không?
[flow The question of the lesson | client sends an order -> server saves it -> the connection drops -> send it again?]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: This is lesson 1 of my notes on backend architecture.
Host: The topic is HTTP, and the design of a REST API.
Host: Here is the question of the lesson.
Host: A client sends an order, and the server saves it.
Host: Then the connection drops, and the client never sees the answer.
Host: May it send the order again?
[points Today | Safe and idempotent methods | The lost response | Status codes, and errors with a structure | Lost updates: two people, one order | Paging: lists with many pages | A worked example, the traps and a quiz]
Host: To answer that, we need the rules for each HTTP method.
Host: Then we look at status codes, and at errors.
Host: Then at two people who change the same order.
Host: Then at lists with many pages.
Host: The HTTP facts were checked against the standard, RFC 9110.
Host: The other sources are on the cards and in the description.
Host: The examples are made up.

## Safe and idempotent
Short: Safe or idempotent? What HTTP promises | GET is safe, PUT and DELETE are idempotent, and POST is neither. | GET là safe, PUT và DELETE là idempotent, còn POST thì không.
[points Two words | Safe: the client requests no change | Idempotent: many identical requests, same intended effect as one | source RFC 9110, 9.2]
Host: Two words describe an HTTP method. One is safe, the other is idempotent.
Host: Safe means, in essence, read-only. The client asks for no change.
Host: A get request is safe. So are head and options requests.
Host: Idempotent means: many identical requests have the same intended effect as one.
Host: Every safe method is also idempotent.
[points The methods you use most | GET: safe and idempotent | PUT and DELETE: not safe, but idempotent | POST: neither | PATCH: neither, by definition | source RFC 9110 and RFC 5789]
Host: A put request is not safe, because it changes something. But it is idempotent.
Host: It says: the thing at this URL should look like this.
Host: Say it twice, and the result is the same.
Host: A delete request is idempotent too.
Host: A post request is neither. Each time, it can create something new on the server.
Host: And a patch request changes a part of a resource.
Host: By definition it is neither, but you can write a patch that is idempotent.
[points Idempotent is about the effect | First DELETE: 204, the order is gone | Second DELETE: 404, the order is still gone | Different answer, same effect | source RFC 9110, 9.2.2]
Host: One detail that people often get wrong.
Host: You delete an order, and you get the code two oh four.
Host: You delete it again, and now you get a 404.
Host: Is the delete method still idempotent? Yes, it is.
Host: The word is about the effect on the server, not about the answer.
Host: The order is gone, both times.

## The lost response
Short: The request timed out. Can you send it again? | A lost answer doesn't tell you if the order was created, and a second POST can create a second order. | Hết giờ chờ không cho biết đơn đã tạo chưa; gửi POST lần nữa có thể tạo đơn thứ hai.
[flow The lost response | client sends POST -> server creates the order -> the answer is lost -> client sends POST again -> a second order]
Host: Now back to our question, the lost response.
Host: The server did the work, but the client never got the answer.
Host: So the client does not know if the order exists.
Host: If the method is idempotent, it can simply send the request again.
Host: The standard allows an automatic retry for exactly this reason.
Host: But with a post request, a second try can mean a second order.
Host: So a client should not retry a post request automatically.
Host: Not unless it knows that a repeat is harmless.
Host: Or that the first request was never applied.
[flow Idempotency-Key | client makes one key per order -> sends it with the POST -> a retry carries the same key -> server recognises it | source IETF draft 09]
Host: How can we make that post request safe to repeat?
Host: With a header called Idempotency-Key.
Host: The client makes one unique key for each order, for example a UUID.
Host: If it has to retry, it sends the same key again.
Host: A server that supports the header has seen that key before.
Host: So it does not create a second order.
[points What the server should do | First request: process it | Later retry: a consistent answer | Retry while it is still running: 409 | Same key, different content: 422 | source IETF draft 09]
Host: The details are in a draft of the IETF.
Host: A draft, not a finished standard. Keep that in mind.
Host: Is the first request finished? Then the retry should get an answer that matches it.
Host: If it is still running, the answer should be 409, a conflict.
Host: And the same key with different content should give a 422.
Host: The idea is already in use. Stripe and Adyen have a header with this name.
[points The other way: PUT | PUT /orders/{acme_order_number} | The client chooses the URL | First put: 201, created | Put again with the same content: 200 or 204, no new order | source RFC 9110, 9.3.4]
Host: There is also a second way, without a special header.
Host: Let the client choose the URL, with its own order number.
Host: Then it can use a put request, and that is idempotent.
Host: The first put request creates the order, with a two oh one.
Host: The second put request replaces it with the same content.
Host: So there is still only one order.

## Status codes
Short: 401 or 403? 400 or 422? | Four status codes that people mix up, and one simple question for each pair. | Bốn mã trạng thái hay bị nhầm, và một câu hỏi đơn giản cho mỗi cặp.
[points The first digit | 2xx: success | 3xx: redirection | 4xx: client error | 5xx: server error | source RFC 9110, 15]
Host: Next, status codes. The first digit gives you the class.
Host: A code that starts with 2 means success.
Host: A 4 means an error on the client side.
Host: And a 5 means an error on the server side.
[points Success | 200: it worked | 201: created; after a POST, with a Location header | 202: accepted, but not finished | 204: it worked, no content | source RFC 9110, 15.3]
Host: For success, learn these 4 codes.
Host: 200 means it worked.
Host: Two oh one means that something new was created.
Host: After a post request, the Location header should say where it is.
Host: Two oh two means accepted, but not finished.
Host: So the answer should point to a place where you can check the status.
Host: And two oh four means it worked, and there is no content to send.
[points Two pairs people mix up | 401: valid credentials are missing | 403: understood, but refused | 400: for example, broken syntax | 422: correct syntax, wrong content | source RFC 9110, 15.5]
Host: Now two pairs that people mix up.
Host: 401 is called Unauthorized, but it is about authentication.
Host: The question behind it is: who are you?
Host: The request has no valid credentials.
Host: 403 says: I understood the request, and the answer is no.
Host: The second pair is 400 and 422.
Host: Broken JSON is a 400.
Host: Correct JSON with a quantity of minus 2 fits a 422.
Host: Some APIs use 400 for both. That is fine, if they are consistent.
[points Wait, then try again | 429: too many requests | 503: the service is unavailable for now | Retry-After: how long to wait | source RFC 6585 and RFC 9110]
Host: And two codes can tell the client to wait.
Host: 429 means too many requests.
Host: 503 means the service is unavailable, but that will probably pass.
Host: Both can carry a Retry-After header, which says how long to wait.

## Errors with a structure
[points Problem Details, RFC 9457 | type: which problem is it | title: a short summary | status: the HTTP status code | detail: what went wrong this time | instance: this single occurrence | source RFC 9457, 3.1]
Host: A status code alone is often not enough for the client.
Host: For example, it does not say which field was wrong.
Host: RFC 9457 gives errors a common format, called Problem Details.
Host: It is a small JSON object with up to 5 standard members.
Host: The important one is the type. It is a URI that names the problem.
[points A made-up example | type: .../problems/insufficient-stock | title: Not enough stock | status: 409 | detail: SKU ACME-42 has 3 units; the order asks for 5 | sku: ACME-42, our own member]
Host: Here is a made-up example: not enough stock.
Host: The detail says: there are 3 units, and the order asks for 5.
Host: That text is for people.
Host: The program should look at the type, and not parse the detail.
Host: And you can add your own members, like the product code here.

## Lost updates
Short: Two people edit one order: who wins? | Without a check, the second save overwrites the first; ETag and If-Match stop that. | Hai người sửa một đơn: ETag và If-Match chặn việc người sau đè người trước.
[flow Lost update | Ann and Ben read the same address -> Ann saves her change -> Ben saves his change -> Ann's change is gone]
Host: Next problem: two people, one order.
Host: Ann and Ben both open the same delivery address.
Host: Ann saves her change. Then Ben saves his, over the old version.
Host: Ann's change is gone, and nobody gets an error.
Host: This is called a lost update.
[flow ETag and If-Match | GET returns an ETag -> PUT sends it in If-Match -> same version: saved, changed since: 412 | source RFC 9110, 13.1.1]
Host: HTTP has a tool for this.
Host: When you read the order, the server sends an ETag.
Host: Think of it as a label for this exact version.
Host: When you save, you send that label back, in a header called If-Match.
Host: If the order has changed since then, the labels do not match.
Host: The server must not apply the change, and it can answer with a 412.
Host: So Ben has to read the order again, and sees what Ann did.

## Paging
[points Offset or cursor? | Offset: skip 50 rows, then read | Rows added or deleted between two pages: the rows shift | A large offset might be inefficient | Cursor: continue after this row; the next page stays | source rest-api.md and PostgreSQL docs]
Host: One more topic: long lists.
Host: The simple way is an offset. Skip 50 rows, and give me the next ones.
Host: But what if a new order lands at the top, between two pages?
Host: The rows shift, and you see one of them twice.
Host: And PostgreSQL still has to compute the rows that it skips.
Host: The PostgreSQL docs say that a large offset might be inefficient.
Host: A cursor says: continue after this row.
Host: A new order at the top does not move the next page.
Host: The link to the next page can be in the body, or in a Link header.

## Worked example
[flow The case | Acme Shop -> our order API -> Example Co]
Host: Let's put it together, with a made-up case.
Host: Acme Shop sends its orders to Example Co, through our API.
[points The endpoints | POST /orders: 201 and Location, or 202 if it takes time | GET /orders/{id}: 200 | GET /orders?after=...&limit=50: 200 and a next link | POST /orders/{id}/cancellation: 200 or 202]
Host: A post request creates an order.
Host: A get request reads one order, or a page of orders.
Host: To cancel an order, we post to a sub-resource, called cancellation.
[points Four problems, four answers | Retry after a timeout: same Idempotency-Key | Example Co needs 20 seconds: 202 and a status link | Both employees edit the address: ETag, then 412 | No postal code: 422 with an RFC 9457 body]
Host: Problem one. Acme gets no answer, and sends the order again.
Host: It sends the same key, so there is still only one order.
Host: Problem two. The system at Example Co needs 20 seconds to create an order.
Host: We do not keep Acme waiting. We answer two oh two, with a link to the status.
Host: Problem three. Two employees change the same address.
Host: The first one wins. The second one gets a 412, and reads it again.
Host: Problem four. The postal code is missing.
Host: The JSON is correct, the content is not. So we answer 422.
Host: And the detail says which field is missing.

## The traps
Short: Four REST API traps | A 404 on the second DELETE, a timeout, a new key for each retry, and a 202 that is not done. | Bốn bẫy khi thiết kế REST API: 404 khi xoá lần hai, hết giờ chờ, đổi key khi gửi lại, và 202 chưa phải là xong.
[points Traps | Second DELETE gives 404: the method is idempotent | The request timed out: no proof that it failed | A new key for each retry: a new order | 401: valid credentials are missing; 403: refused | 202: accepted, the work can still fail]
Host: Now the traps.
Host: The second delete request gives a 404? The method is still idempotent.
Host: The request timed out, so it failed? No. You do not know that.
Host: A new key for every retry? Then each retry looks like a new order.
Host: 401 means no permission? No. It means that valid credentials are missing.
Host: The code 403 means that the server understood, but refuses.
Host: And two oh two does not mean that the work is done. It can still fail later.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now it is time for a short quiz. Answer each question aloud before I do.
[points Question 1 | A POST times out. How can the client retry it safely?]
Host: Question one. A post request times out. How can the client retry it safely?
Host: Answer: with the same Idempotency-Key as the first time, if the server supports it.
[points Question 2 | What is the difference between 401 and 403?]
Host: Question two. What is the difference between 401 and 403?
Host: Answer: 401, valid credentials are missing. 403, the server refuses.
[points Question 3 | The JSON is correct, but the quantity is -2. Which status code?]
Host: Question three. The JSON is correct, but the quantity is minus 2.
Host: The answer is 422. Or 400, if your API always uses that.
[points Question 4 | A client gets a 503 with Retry-After: 30. What does it do?]
Host: Question four. A client gets a 503, and the Retry-After header says 30.
Host: Answer: it waits 30 seconds before it tries again.
[points Question 5 | Which two headers prevent a lost update?]
Host: Question five. Which two headers prevent a lost update?
Host: Answer: the ETag header in the response, and If-Match in the request.

## Recap
[points Recap | PUT and DELETE: idempotent, so a retry is fine | POST: use an Idempotency-Key, or PUT with a known URL | 201 created, 202 accepted, 401 who are you, 403 no | Problem Details: read the type | ETag and If-Match: no lost updates]
Host: Let's recap.
Host: Put and delete requests are idempotent, so the client can retry them.
Host: To make a retry safe, give the post request a key. Or use a put request to a known URL.
Host: Two oh one means created, and two oh two means only accepted.
Host: 401 asks who you are, and 403 says that the server refuses.
Host: The Problem Details format gives an error a type.
Host: And the ETag and If-Match headers stop lost updates.
Host: So, may the client send the order again? Yes, if you designed for it.
Host: Thanks for watching Study notes explained, and see you next time.
