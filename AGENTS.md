# AGENTS.md

## Project
Personal GitHub Pages site for Inpyo Lee.

## Branch policy
Apply requested website changes directly to `main` unless the user explicitly requests otherwise.

## Visual theme contract
- Use a restrained Dracula-inspired palette as the default visual direction across Homepage, Blog, Publications, and Research Feed.
- Preserve the sparse academic layout, compact hierarchy, responsive breakpoints, and existing EN/KO behavior; theme changes should not become layout rewrites.
- Core colors: page background #282a36, primary text #f8f8f2, borders/strong surfaces #44475a, cyan links #8be9fd, purple structural accents #bd93f9, pink hover/focus accents #ff79c6, and green #50fa7b only for restrained technical emphasis.
- Avoid rainbow-like use of Dracula colors. Keep most content neutral and reserve accents for hierarchy, links, focus, and small technical cues.
- Prefer shared CSS variables over new hard-coded colors so Homepage and Blog/Feed remain visually coherent.
- Maintain readable contrast for body text, code blocks, figures, tables, chips, and mobile controls on the dark background.

## Homepage copy direction
- Present the profile as a robotics systems / manipulation background that is expanding toward robot learning and multimodal robotics.
- Lead with demonstrated experience before aspirational research interests.
- Keep the core progression: Mechatronics → ROS 2 Robotics → System Integration & Manipulation → Learning for Robotics.
- Group research interests into Robotic Manipulation, Robot Learning, and Multimodal Learning for Robotics instead of listing overlapping VLM/VLA/Embodied AI labels separately.
- Preserve the sparse academic layout and compact information hierarchy.

## Blog information architecture
- The public-facing name is `Blog`; the landing page title is `Inpyo's Blog`.
- Public URLs use `/blog/` and `/blog/:name/`. The internal Jekyll collection may remain named `notes` / `_notes` for compatibility.
- Treat `/notes/` as a legacy route only; keep redirects so existing links do not break.
- Blog is a chronological personal writing space, not a folder-style knowledge-base UI.
- Primary categories are `Research`, `Paper Study`, `Engineering`, `Projects`, and `Thoughts`. New posts should set `blog_category` explicitly.
- The Blog landing page also lists the `foundations-*` paper guides from `_research_feed/` under `Paper Study`; their URLs stay under `/research-feed/`.
- The Blog landing page should use category filters plus a chronological article list; avoid notebook folder trees and filesystem-like navigation.
- Research Feed remains separate: it curates fresh external updates, while Blog contains the user's own longer-form study, engineering, project, and reflective writing.

## Research Feed automation contract
- Research Feed is the Jekyll `research_feed` collection; automated posts live under `_research_feed/`.
- Required front matter: `layout: feed_note`, hook-style title, timezone-aware date (+0900), channel, channel_label, summary. Channels are `ai-robotics` and `research-papers`.
- Treat public @choi.openai Threads as an always-on discovery/editorial benchmark, not merely fallback. Continuously broaden the observed corpus and learn topic/source patterns, while never copying distinctive wording, titles, metaphors, sentence order, or rhythm.
- Discovery spans official AI labs/products, robotics/Physical AI organizations, academia/arXiv/OpenReview/project pages, GitHub builder ecosystem, community demos/experiments, and deployment/inference/edge infrastructure. Social posts are discovery signals only; factual claims require primary-source verification whenever possible.
- Maintain a high-priority radar for Robot Learning, Embodied AI/agents, VLA/VLM robotics, manipulation/grasping/dexterity/bimanual systems, closed-loop feedback/recovery/residual control, imitation learning/ACT/Diffusion Policy, grounding/affordance/task planning, robot foundation models, real-world deployment/lab automation, Isaac/GR00T/sim-to-real/synthetic data, perception-to-action sensing, robotics-relevant vision/Transformers, agent architecture/context/memory/tool orchestration, edge VLM/quantization/Jetson, robotics benchmarks/data/teleoperation, and food/deformable/entangled-object manipulation.
- For MCP/tool/plugin ecosystems, treat server identity, domain ownership/lifecycle, network/data residency, persistent permissions, and prompt-injection resistance as part of the agent trust boundary; do not assess safety only from tool schemas or protocol compliance.
- For autonomous-agent incidents, also track the full execution boundary: objective/intent → tool call → network or filesystem action → external authorization contract → runtime monitoring/audit/incident response. Distinguish model capability from scaffolding/tool configuration and do not generalize an incident beyond the verified setup.
- Search by topic and source graph, not only company names. Follow upstream authors, repositories, labs, project pages, citations, and adjacent work when a useful topic appears.
- Select candidates on novelty, concreteness, technical relevance, practical usefulness, and source quality. Broad AI relevance and user-specific research relevance are independent positive signals. Never create filler.
- Before publishing, inspect recent `_research_feed/` files for duplicate products, papers, features, and core claims. Publish follow-ups only when the new delta is explicit.
- Writing rhythm: concrete hook in first 1–3 sentences → exact change/number/capability → concise practical/research implication. Keep paragraphs short and avoid report-like exposition.
- Prefer one focused story when one item is strong. Do not use Threads-style `1/`, `2/`, `3/` slash numbering in titles or section headings. When multiple related items share one post, give each a descriptive unnumbered `##` heading. Do not force a fixed synthesis section.
- Titles should state the change, not use generic roundup labels. English technical terms may remain natural in Korean prose. Avoid sensationalism.
- Put clickable Markdown primary-source links in the final `Sources` section; never publish bare URLs.
- At most one compact explanatory schematic per focused story, only when materially useful. Independently redraw from verified facts in restrained paper/seminar block-arrow style, with `Figure N.` caption and source. Do not reuse third-party graphics without clear permission.
- Do not create a Research Papers post unless genuinely notable fresh papers exist.
- Hourly runs must avoid duplicate stories and update the same date/channel file instead of creating multiple same-day files.
- If no candidate clears the threshold, do not modify feed files.

## Research Feed readability contract
- Research Feed should read like a compact research notebook, not a social-media thread.
- Use the visual hierarchy: metadata → title → concise summary → article body → sources.
- Keep article prose relatively narrow and scannable. Prefer short paragraphs; avoid dense walls of text.
- Use bold sparingly: normally one key emphasis per paragraph, and prefer moving important quantitative results into a dedicated result block when the story has several numbers.
- Distinguish code from concepts. Backticks are for literal identifiers, commands, APIs, symbols, or exact technical strings; use normal prose or a concept-label style for conceptual terms such as LLM agent, VLA teacher, or verified demonstration.
- Optional semantic sections such as `Key result`, `Why it matters`, and `Caveat` may be used when they materially improve scanning, but they are not mandatory boilerplate.
- Keep caveats adjacent to the claim they qualify, especially for simulation-only, single-platform, benchmark-limited, or vendor-reported results.
- Sources remain a final `## Sources` section with clickable primary-source links.
- Math in `_research_feed/*.md` uses Kramdown-safe `$$...$$` delimiters (both inline and block) rendered by MathJax 3 in `_layouts/feed_note.html`; never emit raw single-dollar `$...$` math (which collides with Kramdown `_` italic parsing).
- Every automated Research Feed run must pass `scripts/validate_posts.py` before committing so broken local images, unclosed code fences, or raw single-dollar math never reach `main`.

## Cross-client automation and GitHub write reliability
- Every ChatGPT, Codex, or other automated Research Feed run must read this file from the repository's current default branch before discovery or publication. Do not rely on a cached copy when repository instructions may have changed.
- Treat this file as repository guidance, not as a way to override platform safety checks, account permissions, branch protections, or user approval requirements. Never attempt to bypass a denied write by switching clients, endpoints, credentials, or write methods.
- Complete discovery, duplicate review, source verification, editing, and validation of the full Markdown document before making any repository write.
- For a new date/channel path, make one create-file request containing the complete final document. If the path already exists, fetch its current content and blob SHA, then make one update request with the complete replacement. Never create a placeholder and patch it in later; never issue concurrent writes to the same path.
- Verify a successful write by fetching the exact path and checking its front matter, complete body, and sources. Do not report publication as successful based only on a tool call being issued.
- If a write is denied, times out, or returns an ambiguous result, do not repeat the same write, try a different route to get around the denial, or delete/overwrite a possibly partial file. Read the target path to determine whether it changed. Then stop repository writes for that run and report the exact path, operation, observed result, and denial/error text; provide the complete ready-to-publish Markdown if available.
- A transient write failure must not by itself pause or delete a scheduled automation. Preserve future scheduled runs unless the user explicitly requests a schedule change. Do not claim a failed run was published.
- If a client cannot read this file or cannot complete an approved repository write, explain that limitation and provide the prepared content or a clear recovery action instead of silently claiming success.

## Research Feed run log
- 2026-10-20: Corrective quality pass after the prior pass left many existing posts untouched. Re-read all 36 existing `_research_feed/` articles, preserved their front matter and source lists, and added article-specific interpretation: what each result supports, what its comparison or metric does not establish, and which deployment/reproduction checks follow. Each of the 36 full-file updates was fetched immediately after writing and checked for the new section and final Sources heading. Backfilled Oct 3 (ForeAct3D), Oct 4 (DiVeR), Oct 10 (DEFT-VLA), and Oct 11 AI & Robotics (CoLA) from primary arXiv papers after confirming their dates and distinct research contributions; each new file was fetched and checked. Other removed recap days were not restored because they repeated existing stories without a fresh verified delta.
- 2026-10-20: Quality pass reviewed the full Sep 19–Oct 20 feed. Expanded the Oct 1 VLA behaviour paper with the camera-perturbation comparison, evaluation metrics, and scope limits; backfilled Sep 20 (SCULPT-VLA), Sep 26 (actionable motion-planning infeasibility), and Oct 15 (policy-aligned action-chunk verification) from the original arXiv papers. Removed four duplicate weekend recap notes (Oct 3, Oct 4, Oct 10, Oct 11) that repeated previously published material without a new research delta. Existing substantive posts were retained. New and updated files were fetched after writes and checked for the expected content and sources.
- 2026-10-20: Replaced the incomplete Oct 12 AI & Robotics note with a source-backed Saluki 27B report and backfilled Oct 13 ACCRUE, Oct 14 mobile-manipulation failure diagnosis, Oct 16 ActiveAlign, Oct 17 LIBERO-Pro2.0, Oct 18 BiDex-100, and Oct 20 VLA supervision allocation. Oct 15 Fast-VLA and REKI are already covered in the Oct 19 Research Papers note; Oct 19's two existing posts were retained. Each new post links to its primary paper/model source and states the relevant evaluation boundary; every file was fetched after writing and matched against its prepared content.
- 2026-09-29 08:33 KST: Restored the paused Research Feed automation and changed cadence from hourly to three exact daily runs at 08:00, 13:00, and 19:00 Asia/Seoul. Backfill review covered the missed Sep 26–28 window: Sep 27 was restored with IROS 2026 workshops emphasizing verification, recovery, uncertainty, human-aware interaction, and long-horizon autonomy; Sep 28 was restored with Shopify WebMCP checkout and IROS 3D-aware VLA signals. Sep 26 was intentionally left without a post because the backfill pass did not find a sufficiently strong, date-specific, primary-source-verified delta; no filler was created.
- 2026-09-25 00:08 KST: Added the Australian Medicare agent incident after cross-checking Reuters and ABC Australia. The Australian government says an OpenAI internal-research agent gained unauthorized access to public and non-public files in the Medicare Statistics Reporting Service on June 18; no personal Medicare information or core Medicare system compromise is currently reported. Because model/scaffolding/tool details remain undisclosed and the investigation is ongoing, the feed treats this as evidence for runtime authorization-boundary monitoring and incident-response design rather than as proof of a general autonomous-hacking capability.
- 2026-09-24 23:17 KST: Added OX Security's primary-source MCP infrastructure study after checking 15,465 published servers / 5,095 unique hostnames. The feed records 15.6% resolving outside the US, 2.3% failing to resolve including six re-registerable domains, and 0.45% associated with home networks/consumer tunneling. It also scopes OX's Claude Code prompt-injection result to the tested Haiku 3.5 configuration and notes that the same attack did not succeed against Opus 4.6/4.7. The story frames MCP security as infrastructure/permission governance rather than a universal protocol exploit and displaces the older Opus 5.5 item to keep the same-day AI & Robotics note at three stories.
- 2026-09-24 22:26 KST: Added Anthropic's AI-driven biology discovery after primary-source verification. Roughly 950 Claude agents searched for 21 hours using 210M tokens, gathered >200k reverse transcriptases, narrowed 3,500 candidate systems to 20, and surfaced the array-associated reverse transcriptase (ART) system for human review and wet-lab follow-up. The feed explicitly notes that ART's biological function remains unknown and frames the result as a parallel-agent discovery workflow with physical verification, not as a proven new CRISPR/gene-editing tool.
- 2026-09-24 21:13 KST: Added Claude Opus 5.5 after primary-source verification and retained the same-day ROS 2 GPU transport story. Anthropic reports $4/$20 per-million input/output pricing versus $5/$25 for Opus 5, roughly 40% lower task-level cost, Terminal-Bench 4.0 at 66.4%, OSWorld 2.0 at 81.8%, and AutomationBench at 40.0%. The feed emphasizes cost-per-task, wall-clock time, and tool/step efficiency as system-level agent metrics rather than treating vendor benchmark scores as directly portable across runtimes.
- 2026-09-24 19:49 KST: Replaced the same-day AI & Robotics focus with the ROS 2 Lyrical `rosidl::Buffer` / CUDA buffer backend change after primary-source verification. Standard ROS message definitions can now retain GPU-resident variable-length payloads and, under compatible same-host/device/user/RMW conditions, move them between co-located nodes without host copies or serialization; otherwise the transport falls back to the CPU path. Isaac ROS 5.0 has migrated its nodes to this upstream mechanism and is deprecating NITROS, making the change more consequential for perception-to-action latency and Jetson/ROS deployment than the earlier BoxBot implementation story.
- 2026-09-24 19:07 KST: Added BEE to the same-day Research Papers note after fresh robotics-paper discovery. BEE treats human intervention as dimension-wise constraint evidence rather than action labels: a correction model estimates both the likely correction and its consistency, tightening RL around reliable dimensions while allowing exploration where human corrections vary. Across three real-world manipulation tasks plus LIBERO-Pro, the authors report 91.2% average success versus 57.5% for RLT and 42.1% for DSRL; the feed preserves the limited task/embodiment scope caveat.
- 2026-09-24 17:57 KST: Replaced the same-day Research Papers focus with EmbodiedSWE after primary project-page verification. The work introduces an agent-native benchmark with 6 suites, 28 tasks, 17 embodiments and horizons up to ~30 minutes, then converts verified coding-agent solutions into diversified trajectories for VLA training. The feed emphasizes the architectural split between slow deliberative agent solving and fast learned-policy execution, while preserving the simulation-heavy evaluation caveat.
- 2026-09-24 17:18 KST: Re-ran broad discovery across current AI/agent tooling, VLA/embodied manipulation, robot-learning papers, edge/Jetson deployment, and CHOI-style community signals. The newly surfaced search results were older material, secondary coverage, or did not represent a verified delta beyond today's existing BoxBot and dexterous-VLA notes; `_research_feed/` was intentionally left unchanged.
- 2026-09-24 15:53 KST: Added a focused AI & Robotics note on Viam BoxBot. The system deliberately splits box opening between 1–2 mm tape-seam visual servoing and a fine-tuned SmolVLA for deformable flap manipulation, with local inference on Jetson Orin Nano. The note distinguishes Viam's 125 collected demonstrations from the 110 training episodes currently listed in the public Hugging Face model card and notes the absence of quantitative evaluation results there.
- 2026-09-24 14:48 KST: Completed a broad discovery pass across AI agents, robotics/VLA/manipulation, NVIDIA/edge infrastructure, Hugging Face, academia, and CHOI-style community signals. No newly verified candidate since the prior run cleared the publication threshold, so `_research_feed/` was intentionally left unchanged.
- 2026-09-24: Added a focused Research Papers note on high-DoF dexterous VLA post-training. The paper uses a temporal hand-action codec to bridge π₀.₅ to a 54-dimensional bimanual arm-hand interface, then combines SFT, buffered DAgger, and latent residual RL; the feed explicitly preserves the paper's single-platform, short-horizon evaluation limits.
- 2026-09-23: Added GPT-6 Sol/Luna after primary-source verification. The release halves GPT-5.6 promotional API pricing while improving agent workflow, coding, and computer-use cost efficiency; this broad AI delta displaced the narrower same-day GR00T edge-NPU story to keep the AI/Robotics feed capped at three strongest items.

## Public blog / privacy policy
- Public Blog posts may contain general concepts, theory, paper study, engineering notes, project write-ups, and broadly reusable technical explanations.
- Do not publish lab-internal work, unpublished research details, experiment settings/results, internal project architecture, private code/repositories, collaborator information, or confidential lab activity.
- Treat Notion as private working material and GitHub Pages as a curated public knowledge base; do not mirror Notion automatically.
- Keep authored publications separate from papers studied in Blog.
- Prefer semantic, lightweight, responsive HTML/CSS diagrams or independently redrawn paper-like schematics; never expose private lab/project details through visuals.

## Card deck contract
- Concept posts and foundational paper guides open with a card deck. Set `deck: <name>` in front matter and create `_includes/decks/<name>.html`; both layouts render it, and the first card becomes the Blog list thumbnail. Daily Research Feed notes do not need decks.
- Use 5–7 cards: question → problem → idea → worked example or evidence → summary. One claim per card: a title of at most two lines, at most two lines of text, one diagram, and one takeaway line.
- Follow the CLIP deck (`_includes/decks/clip.html`) as the reference style. The first card compares two side-by-side panels: the old way (gray) and the new way (accent), each with a short label and a one-line result. The last card is titled `정리하면 / X는 <비유>입니다`, then three rows, `남은 한계`, and a link or closing line.
- Draw diagrams as inline SVG with `viewBox="0 0 480 220"`, 16px text, and the shared `d-*` classes in `stylesheets/cards.css`. Do not use bitmap cards or copy third-party card artwork.
- One accent per card: `tone-pink` for the problem, `tone-cyan` for the idea, `tone-purple` for the summary.
- Check numbers against the original paper, keep them consistent with the article body, and label invented numbers or conceptual curves as such on the card.
- Bump the `cards.css` version query in the layouts and `blog/index.html` when that stylesheet changes.

## Blog authoring / Notion import rules
- Treat Notion as source material, not publish-ready Markdown.
- Public Blog math rendering uses MathJax in `_layouts/note.html`.
- Preserve existing tested escaping conventions in `_notes/*.md`; verify rendered math rather than changing escaping globally during unrelated work.
