# Claude API Rate Limits

*Summarized from Anthropic's official documentation (platform.claude.com), current as of July 2026.*

## Two Kinds of Limits

1. **Spend limits** — maximum monthly cost an organization can incur.
2. **Rate limits** — maximum API requests over a defined period, measured in requests per minute (RPM), input tokens per minute (ITPM), and output tokens per minute (OTPM), set per model class.

Limits are enforced at the organization level using a **token bucket algorithm** — capacity replenishes continuously rather than resetting at fixed intervals. Exceeding a limit returns an HTTP 429 error with a `retry-after` header.

## Usage Tiers and Monthly Spend Caps

| Tier | Monthly Spend Cap |
|---|---|
| Start | $500 USD |
| Build | $1,000 USD |
| Scale | $200,000 USD |
| Custom | No cap — arranged with account team |

Organizations move up tiers automatically based on usage history and account standing. New orgs may start below standard limits while account history builds.

## Rate Limits by Tier (Messages API, per model)

**Start tier**: 1,000 RPM across all models. Opus/Sonnet/Haiku 4.x models get 2,000,000 ITPM / 400,000 OTPM; Claude Fable 5 gets 500,000 ITPM / 100,000 OTPM.

**Build tier**: Claude Fable 5 gets 2,000 RPM, 1,500,000 ITPM, 300,000 OTPM. Opus/Sonnet/Haiku 4.x get 5,000 RPM, 5,000,000 ITPM, 1,000,000 OTPM.

**Scale tier**: Claude Fable 5 gets 4,000 RPM, 4,000,000 ITPM, 800,000 OTPM. Opus/Sonnet/Haiku 4.x get 10,000 RPM, 10,000,000 ITPM, 2,000,000 OTPM.

Note: Opus rate limits apply as a *combined* total across Opus 4.8/4.7/4.6/4.5 traffic. Sonnet 4.x limits combine Sonnet 4.6 and 4.5 traffic, but Claude Sonnet 5 has its own separate limit.

## Cache-Aware ITPM (Important Nuance)

For most Claude models, **only uncached input tokens count toward ITPM**. Specifically:
- `input_tokens` (tokens after the last cache breakpoint) — counts toward ITPM
- `cache_creation_input_tokens` — counts toward ITPM
- `cache_read_input_tokens` — does **not** count toward ITPM (except for Claude Haiku 3.5, which does count it)

Example: with a 2,000,000 ITPM limit and 80% cache hit rate, you could effectively process 10,000,000 total input tokens/minute, since cached tokens are "free" from a rate-limit perspective. This makes prompt caching a key lever for increasing effective throughput.

OTPM is evaluated in real time based on actual output tokens generated — `max_tokens` does not factor into the OTPM calculation, so setting a high `max_tokens` has no rate-limit downside.

## Message Batches API Limits

Separate limits apply, shared across all models. Start tier: 1,000 RPM, 200,000 batch requests in the processing queue, 100,000 max per batch. Build tier: 2,000 RPM, 300,000 queue. Scale tier: 4,000 RPM, 500,000 queue.

## Response Headers

Every API response includes headers showing current rate limit status: `anthropic-ratelimit-requests-limit/remaining/reset`, and equivalent headers for tokens, input-tokens, and output-tokens. The `anthropic-ratelimit-tokens-*` headers reflect whichever limit is currently most restrictive (e.g. a workspace-level cap if one applies).

## Workspace-Level Limits

Organizations can set custom, lower spend/rate limits per workspace (except the default workspace) to prevent one workspace from consuming a disproportionate share of the org's total limit. Unused workspace capacity remains available to other workspaces. Org-wide limits always apply as a hard ceiling regardless of how workspace limits sum up.
