# Claude Context Windows and Extended Thinking

*Summarized from Anthropic's official documentation (platform.claude.com), current as of July 2026.*

## What the Context Window Is

The context window is all the text a model can reference when generating a response, including the response itself — a "working memory," distinct from the training corpus. Everything in a request counts toward it: the system prompt, every message (including tool results, images, documents), and tool definitions, plus the output Claude generates (including thinking). As token count grows, accuracy and recall can degrade — a phenomenon called **context rot** — so curating what's in context matters as much as how much space is available.

## Context Window Sizes

- Claude Opus 4.8, Opus 4.7, Opus 4.6, Sonnet 5, Sonnet 4.6: **1M tokens**, available by default with no beta header needed, billed at standard pricing.
- Claude Fable 5 and Mythos 5: **1M tokens**, up to 128k output tokens per request.
- Other models (e.g. Sonnet 4.5): **200k tokens**.
- A single request can include up to 600 images/PDF pages for 1M-context models, or 100 for 200k-context models.

## Context Awareness

Claude Sonnet 5, Sonnet 4.6, Sonnet 4.5, and Haiku 4.5 have **context awareness** — they track their remaining token budget throughout a conversation automatically (no setup needed). The API injects a budget tag into the system prompt (e.g. `<budget:token_budget>200000</budget:token_budget>`) and updates it after each tool call (e.g. `<system_warning>Token usage: 35000/200000; 165000 remaining</system_warning>`). Opus 4.7+, Fable 5, and Mythos 5 don't receive these injected tags — they instead support explicit "task budgets" (beta).

## Managing Long Conversations

**Server-side compaction** is the primary strategy for context management in long-running conversations — it automatically summarizes earlier parts of the conversation server-side so it can continue past context limits. Available in beta for Fable 5, Mythos 5, Opus 4.8, Mythos Preview, Opus 4.7, Opus 4.6, Sonnet 5, and Sonnet 4.6. For more targeted control, **context editing** offers tool-result clearing and thinking-block clearing.

## Overflow Behavior

If input alone exceeds the context window, the API returns a 400 error ("prompt is too long"). On Claude 4.5+ models, if input + `max_tokens` exceeds the window, the request is still accepted, and if generation actually hits the limit it stops with `stop_reason: "model_context_window_exceeded"`. Earlier models return a validation error instead unless you opt in via beta header.

## Extended Thinking (Manual Mode)

Manual extended thinking lets you set a fixed reasoning budget: `thinking: {type: "enabled", budget_tokens: N}`. Rules:
- Minimum `budget_tokens`: 1,024 (API rejects smaller).
- Must be less than `max_tokens` (thinking tokens count toward `max_tokens`), except with interleaved thinking.
- Thinking budgets above 32k tokens should use batch processing to avoid timeout/connection issues.
- The budget is a target, not a strict cap — actual usage varies; `max_tokens` remains the hard ceiling.

**Deprecation status**: manual extended thinking is deprecated (but functional) on Opus 4.6 and Sonnet 4.6. It's rejected with a 400 error on Opus 4.7, Opus 4.8, Sonnet 5, Fable 5, and Mythos 5 — these models use **adaptive thinking** instead, where Claude decides whether/how much to think, controlled via an `effort` level (`low`/`medium`/`high`) rather than a token budget.

## Interleaved Thinking

Lets Claude reason between tool calls within a single turn. Automatic on adaptive-thinking models; requires the `interleaved-thinking-2025-05-14` beta header on Opus 4.5, Sonnet 4.5, and earlier Claude 4 models. Claude Haiku 4.5 does not support it at all.

## Migrating Manual → Adaptive Thinking

Remove `budget_tokens`, set `thinking: {type: "adaptive"}`, and control depth via `output_config: {effort: "high"}` (matches the API default). Behavioral difference: with adaptive thinking, Claude may skip thinking entirely on easy inputs at lower effort levels, rather than always thinking as manual mode does.
