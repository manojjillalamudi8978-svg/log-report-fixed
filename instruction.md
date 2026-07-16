There is an Apache-style access log at `/app/access.log`. Parse it and write a
summary report to `/app/report.json`.

The report must be a single JSON object with exactly these keys:

- `total_requests` (integer) — the total number of non-empty log lines.
- `unique_ips` (integer) — the number of distinct client IP addresses
  (the first whitespace-separated field of each line).
- `top_path` (string) — the request path (e.g. `/index.html`) that appears
  most often across all `GET`/`POST`/`PUT`/`DELETE`/`HEAD`/`PATCH` request
  lines. If there is a tie, any one of the tied paths is acceptable.

Success criteria:

1. `/app/report.json` exists, is valid JSON, and is an object containing
   exactly the keys `total_requests` (int), `unique_ips` (int), and
   `top_path` (str).
2. `total_requests` exactly matches the number of non-empty lines in
   `/app/access.log`.
3. `unique_ips` exactly matches the number of distinct client IPs in
   `/app/access.log`.
4. `top_path` matches the most frequent request path in `/app/access.log`
   (or is tied for most frequent).
