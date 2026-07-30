# Tool Use with Claude

*Summarized from Anthropic's official documentation (platform.claude.com), current as of July 2026.*

## What Tool Use Is

Tool use lets Claude call functions that you define or that Anthropic provides. Claude decides when to call a tool based on the user's request and the tool's description, then returns a structured call. Your application executes **client tools**; Anthropic executes **server tools** on its own infrastructure.

## Client Tools vs Server Tools

- **Client tools** run in your application. This includes tools you define yourself, plus Anthropic-schema tools like `bash` and `text_editor` where Anthropic publishes the schema but your app still executes the call. Claude responds with `stop_reason: "tool_use"` and one or more `tool_use` content blocks; your code executes the operation and sends back a `tool_result` block.
- **Server tools** — such as `web_search`, `web_fetch`, `code_execution`, and `tool_search` — run entirely on Anthropic's infrastructure. You receive results directly without writing handler code.

## The Round Trip (Client Tools)

1. You send a request defining a tool via `input_schema` (JSON Schema: type, properties, required fields).
2. Claude replies with a `tool_use` block naming the tool and its arguments.
3. Your code executes the tool and sends the result back as a `tool_result` block in a follow-up request, along with the full prior conversation.
4. Claude uses the result to produce its final text answer.

Example tool definition shape:
```json
{
  "name": "get_weather",
  "description": "Get the current weather for a given location.",
  "input_schema": {
    "type": "object",
    "properties": {
      "location": {"type": "string", "description": "City and state, e.g. San Francisco, CA"}
    },
    "required": ["location"]
  }
}
```

## When Claude Calls a Tool

With the default `tool_choice: {"type": "auto"}`, Claude decides per turn whether to call a tool or answer directly — it calls a tool when the request matches the tool's described capability and the answer isn't already in context. This behavior is steerable via system prompt instructions (e.g. "Always call a tool first before responding" increases tool use; "Use your judgment" keeps it conservative). To force tool use rather than rely on prompting, set `tool_choice` explicitly. Adding `strict: true` to a tool definition guarantees Claude's calls conform exactly to your schema.

**Missing parameters:** If a required parameter is missing from the user's prompt, Claude Opus is more likely to recognize this and ask for it. Claude Sonnet might ask, or might infer/guess a reasonable value instead — this behavior is not guaranteed, especially for ambiguous prompts or less capable models.

## Categories of Tools

- **Your own tools** — you write the schema, your app executes each call.
- **Anthropic-schema client tools** — Anthropic publishes the schema and trains Claude on it, but your app still executes the call: memory tool, bash tool, text editor tool, computer use tool.
- **Server tools** — run on Anthropic's infrastructure with no handler code needed: web search, web fetch, code execution, advisor tool, tool search tool, MCP connector.

## Pricing

Tool use requests are priced by: (1) total input tokens including the `tools` parameter, (2) output tokens generated, (3) for server-side tools, additional usage-based charges (e.g. web search charges per search performed). Using `tools` at all adds a special system prompt; the token overhead varies by model and by whether `tool_choice` is `auto`/`none` vs `any`/`tool` — for example, Claude Opus 4.8 adds 290 tokens for auto/none and 410 tokens for any/tool. If no tools are provided and tool_choice is `none`, there's no additional overhead.

## Parallel Tool Use and MCP

Claude can call several tools at once (parallel tool use), or you can restrict it to one call per turn with `disable_parallel_tool_use: true`. For connecting to Model Context Protocol (MCP) servers, use the MCP connector rather than building a custom MCP client.
