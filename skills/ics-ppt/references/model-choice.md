# Which AI model to use for building PPTs (research, Oct 2026)

Two different ways to make slides decide the answer:
- **Path A, code-generated (python-pptx / PptxGenJS)**: what ICS uses. Success depends on coding
  quality and following detailed instructions (geometry, brand, template merge).
- **Path B, ready-made slide tools** (Gamma, Copilot, ChatGPT PPT add-in): different need, not our method.

Findings:
- PageOn: "Claude produces the most sophisticated code-generated slides we've seen from any general-purpose AI."
- BuildFastWithAI (2026): Claude Opus leads coding and agentic reasoning.
- DrLambda benchmark (128 decks, 2026): GPT-5.6 4.64/5 and Claude Opus 4.59/5 tied at the top,
  above Gemini 3.1 Pro 4.18 and GPT-4o 3.96. ChatGPT gives the cleanest outlines.

Recommendation for ICS:
- **Build** sessions: pin **Claude Opus** (Sonnet for quick iterations). Do not leave it on Auto.
- **Drafting** titles and copy: Claude or GPT-5 are both fine.
- A better model does not remove the host's lack of a renderer; visual QA still needs Farhan's eyes.

Sources:
- [DrLambda benchmark](https://blog.drlambda.ai/guides/best-ai-model-for-presentations-benchmark)
- [PageOn — Claude for presentations](https://www.pageon.ai/blog/claude-presentation)
- [BuildFastWithAI — Best AI models 2026](https://blog.buildfastwithai.com/best-ai-models-may-2026)
- [MindStudio — Gamma vs ChatGPT vs Claude vs Gemini](https://www.mindstudio.ai/blog/gamma-vs-chatgpt-vs-claude-vs-google-slides-gemini-best-ai-presentation-tool-2026)
- [multiple.chat — Best AI for presentations](https://tools.multiple.chat/best-ai-for-presentations)
- [Felo — PPT skills for Claude Code](https://felo.ai/blog/10-best-ai-ppt-skills-claude-code-cli-2026/)
