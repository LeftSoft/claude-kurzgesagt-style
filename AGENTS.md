# Guide for AI assistants

The user wants to make a short animated science explainer in a measured flat-vector space-documentary style.

1. Read `skill/space-explainer-style/SKILL.md` and `STYLEBOOK.md`. Follow the workflow there step by step.
2. Ask the user for their topic and how long the film should be (40 s is a good first target).
3. Help them write the hook first, using the script rules, with a source for every number.
4. Help them build it with any code-to-video tool they have (the example in `film/` uses HyperFrames).
5. Have them measure the render with `tools/visual_metrics.py` and compare it with `data/visual_reference.json`,
   then iterate and keep a version log like `film/VERSIONS.md`.

Rules: their own characters, colours and story; never copy the measured channel's characters, logo or script;
never put API keys in files.
