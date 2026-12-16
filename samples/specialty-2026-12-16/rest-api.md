# Lesson 2026-12-16: HTTP and REST API design — methods, safe retries, status codes, errors and paging

Track: backend architecture notes, lesson 1. No earlier lesson is needed.

The question of the lesson: **a client sends a request, the connection drops, and no answer comes back. May it send the
request again?** The answer depends on the HTTP method, and it shapes the whole API.

The HTTP facts below were checked on 2026-12-16 against the documents linked next to them. "The standard" means RFC 9110
(HTTP Semantics). Lines marked *convention* are common practice, not a rule of HTTP. All examples are made up (Acme
Shop, Example Co).

## Concept

### Methods: safe and idempotent

- A method is **safe** when it is essentially read-only: the client does not ask for a change on the server. GET, HEAD,
  OPTIONS and TRACE are safe. https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.1
- A method is **idempotent** when several identical requests have the same intended effect on the server as one. PUT,
  DELETE and all the safe methods are idempotent. https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2
- **POST** is not on that list. It asks the resource to process the content in its own way, for example to create a new
  resource. https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.3
- **PATCH** changes a part of a resource. It is neither safe nor idempotent by definition, although one PATCH request can
  be written so that it is idempotent. https://www.rfc-editor.org/rfc/rfc5789.html#section-2
- **PUT** creates or replaces the state of the resource at a URL that the client already knows.
  https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.4
- Idempotent is about the **intended effect**, not about the response. The second DELETE may answer 404, and DELETE is
  still idempotent: the resource is gone either way. The standard says that "the response might differ".

| Method | Safe | Idempotent | Typical use |
|---|---|---|---|
| GET, HEAD, OPTIONS | yes | yes | read |
| PUT | no | yes | create or replace at a known URL |
| DELETE | no | yes | delete |
| POST | no | no | create, or start an action |
| PATCH | no | no | change a part |

### The lost response

- The server does the work, then the connection closes before the client can read the answer. The client cannot know
  if the request succeeded.
- An idempotent request can be repeated automatically. A client **should not** automatically retry a method that is not
  idempotent, unless it knows that the request is idempotent anyway, or that the first one was never applied.
  https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2
- So a repeated POST can create **two orders**.

### Idempotency-Key: a POST that can be retried

- The client creates a unique key for each operation and sends it in the **`Idempotency-Key`** header. A retry carries the
  **same** key, so the server recognises it. A UUID or a similar random value is recommended.
- It is an **IETF draft**, not an RFC: draft-ietf-httpapi-idempotency-key-header, version 09 of 21 November 2026, still
  an active Internet-Draft on 2026-12-16. https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- What the draft says the server should do: process the first request normally; answer a later retry with a response
  consistent with the completed request; answer **409** while the first one is still running; answer **422** when the same
  key comes with a different payload.
- The draft lists Stripe and Adyen among the APIs with a header of this name. Stripe's API v1 saves the status code and
  the body of the first request, and returns them for a retry with the same key.
  https://docs.stripe.com/api/idempotent_requests
- The other way: let the client choose the URL, and use **PUT** with the client's own order number.

### Status codes

The first digit is the class: 2xx success, 3xx redirection, 4xx client error, 5xx server error. A client must understand
the class even when it does not know the code. https://www.rfc-editor.org/rfc/rfc9110.html#section-15

| Code | Meaning |
|---|---|
| 200 OK | it worked, and the content depends on the method |
| 201 Created | a new resource exists; after a POST, the `Location` header should point to it |
| 202 Accepted | accepted, not finished; the response ought to point to a status monitor |
| 204 No Content | it worked, and there is nothing more to send |
| 400 Bad Request | the server sees a client error, for example broken syntax |
| 401 Unauthorized | no valid authentication credentials; must carry `WWW-Authenticate` |
| 403 Forbidden | understood, but refused |
| 404 Not Found | no current representation, or the server does not want to say that one exists |
| 409 Conflict | a conflict with the current state of the resource |
| 412 Precondition Failed | a condition in the request headers was false |
| 422 Unprocessable Content | the syntax is correct, but the instructions cannot be processed |
| 429 Too Many Requests | rate limiting; may carry `Retry-After` (RFC 6585) |
| 500 Internal Server Error | an unexpected condition on the server |
| 503 Service Unavailable | overload or maintenance, probably temporary; may carry `Retry-After` |

- **401 or 403:** 401 asks "who are you?". 403 says "I understand, and the answer is no". A 403 can also have reasons that
  have nothing to do with the credentials. https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4
- **400 or 422:** broken JSON is a 400. Correct JSON with a quantity of -2 fits 422. An API that always uses 400 is also
  fine, when it is consistent (*convention*).
- Rate limiting and the 429 code: https://www.rfc-editor.org/rfc/rfc6585.html#section-4

### Errors with a structure: Problem Details (RFC 9457)

The media type is `application/problem+json`. There are five standard members: `type`, `title`, `status`, `detail` and
`instance`. An API may add its own. https://www.rfc-editor.org/rfc/rfc9457.html#section-3

```json
{
  "type": "https://api.example.com/problems/insufficient-stock",
  "title": "Not enough stock",
  "status": 409,
  "detail": "SKU ACME-42 has 3 units; the order asks for 5.",
  "instance": "/orders/ord_7f3a",
  "sku": "ACME-42"
}
```

Clients must use `type` to identify the problem. They should not parse `detail`: it is text for people.

### Two people, one resource: ETag and If-Match

- GET returns an **ETag**, an opaque value for the current version of the resource.
  https://www.rfc-editor.org/rfc/rfc9110.html#section-8.8.3
- The client sends it back in **If-Match** with its PUT or PATCH. If the resource has changed, the condition is false, the
  server must not perform the method, and it can answer **412**. This prevents the **lost update**.
  https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1

### Paging

- **Offset and limit** is simple. But when a row is added or deleted between two pages, the rows shift, and a client can
  see a row twice or miss one. PostgreSQL also has to compute the skipped rows, so a large offset might be inefficient.
  https://www.postgresql.org/docs/current/queries-limit.html
- A **cursor** says "after this row", so a new row at the front does not move the next page.
- The link to the next page can be in the body, or in a **Link** header with `rel="next"`.
  https://www.rfc-editor.org/rfc/rfc8288.html#section-3 · the GitHub REST API does this:
  https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api

### URLs (*convention*)

Use plural nouns: `/orders`, `/orders/{id}`, `/orders/{id}/items`. An action that does not fit can be a sub-resource:
`POST /orders/{id}/cancellation`.

## Worked example

A made-up case. **Acme Shop** sells products and sends each order to **Example Co**, through an API that we design.

1. **Endpoints.** `POST /orders` → 201 with `Location`. `GET /orders/{id}` → 200. `GET /orders?after=<cursor>&limit=50` → 200
   with a link to the next page. `POST /orders/{id}/cancellation` → 200, or 202 when it takes time.
2. **The timeout.** Acme gets no answer and sends the same order again. Two ways to avoid a duplicate: an
   `Idempotency-Key` on the POST, or `PUT /orders/{acme_order_number}`. The first PUT answers 201, and a repeat with the
   same content answers 200 or 204.
3. **The slow system.** Example Co needs 20 seconds to create an order. Answer **202** at once, and give Acme a link where
   it can read the status.
4. **Two employees** change the delivery address at the same time. Both read the same ETag. The first update matches and
   works. The second one carries the old ETag and gets **412**. It has to read the order again.
5. **A missing postal code.** The JSON is correct, the content is not: **422**, with a problem type "invalid-address" and a
   detail that says which field is missing.

## Edge cases

- "The second DELETE returned 404, so DELETE is not idempotent" → it is. Idempotent is about the effect, not the response.
- "The request timed out, so it failed" → you do not know that. The server may have finished the work.
- "A new key for every retry" → the server sees a new operation. Keep the same key for the same operation.
- "401 means no permission" → 401 means that valid credentials are missing. A refusal is 403.
- "202 means done" → it means accepted. The work can still fail later.
- 5xx and a POST: the server error does not tell you if the order was created. Without a key, do not retry automatically.

## Quiz

1. The client sends a DELETE twice, and the second answer is 404. Is DELETE still idempotent?
   Answer: Yes. Idempotent is about the effect on the server, not about the response.
2. What is the difference between 401 and 403?
   Answer: 401: valid credentials are missing. 403: the server understood the request, and refuses it.
3. The JSON is correct, but the quantity is -2. Which status code?
   Answer: 422. An API that always uses 400 is fine too, when it is consistent.
4. A client gets a 503 with Retry-After: 30. What does it do?
   Answer: Wait 30 seconds before it tries again.
5. Which two headers prevent a lost update?
   Answer: ETag in the response, and If-Match in the request. A mismatch gives 412.
6. A POST times out. How can the client retry it safely?
   Answer: With the same Idempotency-Key as the first time.
7. Which status code and which header belong to a new resource after a POST?
   Answer: 201 Created, with the Location header.
8. Why is a cursor better than an offset for data that changes all the time?
   Answer: New rows do not shift the next page, and there is no large offset to skip.
