---
name: learn
description: Deep, clear concept explanations using continuous prose and Mermaid diagrams, backed by web search for accuracy. Only invoke when the user explicitly activates or calls the learn skill.
---

# Learn

Explain a concept, system, or topic clearly using well-connected prose paragraphs and Mermaid diagrams, grounded in up-to-date web search results when needed.

## When to Use

- Only activate when the user explicitly calls or invokes the `learn` skill (e.g., `/learn`, "use learn skill", "dùng skill learn").
- Do NOT auto-trigger on general questions or normal explanation requests.

## Workflow

1. **Assess Need for Web Search:**
   - Check if the topic involves recent developments, version-specific behavior, real-world facts, or context that could be outdated.
   - If yes, search the web first to gather accurate, current facts matching the user's context.
   - If the topic is timeless foundational theory (e.g., classic algorithms, math proofs), skip web search and answer directly.

2. **Plan the Visual Structure:**
   - Choose the Mermaid diagram type that best matches the subject:
     - `flowchart TD` or `flowchart LR` for processes, architecture, or decision flows.
     - `sequenceDiagram` for interactions, protocols, or step-by-step communication over time.
     - `mindmap` or `classDiagram` for taxonomies, relationships, or structural breakdowns.
   - Decide whether a single overview diagram at the start or inline diagrams after key sections makes the explanation easiest to follow.

3. **Write Continuous, Clear Prose:**
   - Write in cohesive, flowing paragraphs (short to medium-long) rather than fragmented bullet-point lists.
   - Connect ideas logically with clear transitions so each paragraph builds naturally on the previous one.
   - Match the language of the user's prompt while keeping established technical or domain terms in their original English form (e.g., *event loop*, *dependency injection*, *consensus*).

4. **Verify Mermaid Syntax:**
   - Wrap diagrams in fenced `mermaid` code blocks.
   - Keep node labels short and quote labels containing special characters like parentheses, brackets, or colons (e.g., `A["Process (Step 1)"]`).
   - Avoid overly dense diagrams with more than 12-15 nodes so they remain readable.

## Gotchas

- **Bullet overload:** Avoid turning the explanation into nested bullet lists. Use paragraphs to explain *how* and *why* things work together.
- **Broken Mermaid syntax:** Unquoted special characters (`( ) [ ] : "`) inside Mermaid node text frequently break rendering. Always wrap complex labels in double quotes `""`.
- **Stale facts:** Never guess recent library versions, APIs, or current events. Run a web search whenever accuracy depends on up-to-date context.
