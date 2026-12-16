# Lab 10 Outcome

The source code shows Sentry initialized with Flask integration, request breadcrumbs, user/version/environment tags, and custom warning events for invalid login and suspicious page values. The `/sentry-debug` and `/custom-error` routes remain available as intentional error tests.

The four handlers are fixed: registration validates required fields and handles duplicate usernames (400/409); post creation rolls back and returns 409 on database conflicts; missing users return 404; and invalid page values return 400. The suspicious-page event is retained.

**Assessment:** The code-side work is present. `SENTRY_DSN` is read from the environment rather than embedded in the source. The current Sentry configuration does not include `send_default_pii=True`, which appears in the supplied guide. No screenshots or saved static-analysis output were found in the workspace, so Sentry event timestamps, analysis results, and Slack alert delivery cannot be confirmed from these files. No tests or commands were rerun for this report.
