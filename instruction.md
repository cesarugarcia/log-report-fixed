Analyze the Apache-style access log at /app/access.log and write the summary to /app/report.json. Each non-empty input line represents one request. The first whitespace-delimited field is the client IP address. Inside the quoted request, the request target is the token between the HTTP method and the HTTP version.

1. /app/report.json must be a valid JSON object with exactly the keys "total_requests", "unique_ips", and "top_path". The first two values must be JSON integers, and "top_path" must be a JSON string.
2. "total_requests" must equal the number of non-empty records in /app/access.log.
3. "unique_ips" must equal the number of distinct client IP addresses in /app/access.log.
4. "top_path" must be the request target that occurs most often in /app/access.log.
5. Do not modify /app/access.log.
