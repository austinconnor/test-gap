# Architecture

test-gap is split into deterministic stages: config loading, file discovery, language analysis, coverage parsing, test-file analysis, scoring, suggestions, prompts, reports, and CLI commands.

The language layer returns common `AnalysisTarget` objects. Scoring is independent of language-specific parsing so future Go, Rust, Java, and C# analyzers can be added without rewriting reports or prompts.

