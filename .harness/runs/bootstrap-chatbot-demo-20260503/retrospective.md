# Retrospective

- What worked: Using docs-first artifacts plus a dry-run made the bootstrap intent explicit before any target writes happened.
- What failed: Nothing material failed during this run.
- Durable lessons: The bootstrap script correctly excludes source-side transient run artifacts, renders target-specific entry docs, and records the target bootstrap metadata separately from the template repository.
- Follow-up actions: Customize the target repository's tool policy or adapter surface only after explicit project approval if `chatbot_demo` needs a narrower or broader tool set.
