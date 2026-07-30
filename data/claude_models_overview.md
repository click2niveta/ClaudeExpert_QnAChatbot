# Claude Models Overview

*Summarized from Anthropic's official documentation (platform.claude.com), current as of July 2026.*

## Choosing a Model

Anthropic recommends starting with **Claude Opus 4.8** for complex agentic coding and enterprise work. For workloads needing the absolute highest capability, **Claude Fable 5** is the top-tier option. All current Claude models support text and image input, text output, multilingual use, and vision. Models are available via the Claude API, Amazon Bedrock, Google Cloud, and Microsoft Foundry.

## Latest Model Lineup

| Model | API ID | Description | Pricing (input/output per MTok) |
|---|---|---|---|
| Claude Fable 5 | `claude-fable-5` | Next-gen intelligence for long-running agents | $10 / $50 |
| Claude Opus 4.8 | `claude-opus-4-8` | Complex agentic coding and enterprise work | $5 / $25 |
| Claude Sonnet 5 | `claude-sonnet-5` | Best combination of speed and intelligence | $3 / $15 (intro pricing $2/$10 through Aug 31, 2026) |
| Claude Haiku 4.5 | `claude-haiku-4-5-20251001` | Fastest model with near-frontier intelligence | $1 / $5 |

There is also **Claude Mythos 5** (`claude-mythos-5`), which shares Fable 5's specs and pricing but is invitation-only, offered through Project Glasswing for defensive cybersecurity workflows — no self-serve sign-up.

## Context Windows and Output Limits

- Claude Fable 5, Opus 4.8, Sonnet 5: **1M token context window**, up to 128k output tokens per request.
- Claude Haiku 4.5: **200k token context window**, up to 64k output tokens.
- On the Message Batches API, several models (Opus 4.8, 4.7, 4.6, Sonnet 5, Sonnet 4.6) support up to 300k output tokens using a beta header.

## Knowledge Cutoffs

- Claude Fable 5, Opus 4.8, Sonnet 5: reliable knowledge cutoff January 2026, training data cutoff January 2026.
- Claude Haiku 4.5: reliable knowledge cutoff February 2025, training data cutoff July 2025.

"Reliable knowledge cutoff" is the date through which a model's knowledge is most extensive and reliable; "training data cutoff" is the broader range of training data used — these can differ.

## Thinking Support

- Claude Fable 5, Opus 4.8, Sonnet 5: do **not** support manual extended thinking (`thinking.type: "enabled"`), but support **adaptive thinking**, which is always on for Fable 5 and optional for Opus 4.8/Sonnet 5.
- Claude Haiku 4.5: supports manual extended thinking, not adaptive thinking.

## Model IDs and Versioning

Every Claude model ID is a pinned snapshot — not an evergreen pointer, even for dateless IDs starting with the Claude 4.6 generation onward. Models with a date suffix (e.g. `-20250929`) are fixed to that release. For older models, the "API alias" is a convenience pointer that resolves to a dated model ID.

## Legacy Models

Older models still available include Claude Opus 4.7, Opus 4.6, Sonnet 4.6, Sonnet 4.5, Opus 4.5, and Opus 4.1 (deprecated — retires August 5, 2026, migrate to Opus 4.8). Pricing for legacy Opus models is generally $5/$25 per MTok (Opus 4.1 was priced higher at $15/$75). Legacy Sonnet models are $3/$15 per MTok.

## Programmatic Model Info

You can query model capabilities and token limits via the Models API, which returns `max_input_tokens`, `max_tokens`, and a `capabilities` object for every available model.
