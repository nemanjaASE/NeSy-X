# Benchmarks

**English** | [Srpski](README.sr.md)

Benchmarks run independently of the single-case pipeline. [Symptom extraction](symptom-extraction/README.md) compares language models that extract present and denied symptoms from a patient's text. [Semantic mapping](semantic-mapping/README.md) supports pinned model configurations, a fixed ontology snapshot, grouped threshold selection, and comparison of saved runs. [Disease inference](disease-inference/README.md) scores a frozen disease–symptom snapshot of the graph with the pipeline's ranking and filtering rules, and reports ties and abstentions explicitly. The [UQM benchmark](uqm/README.md) builds cases with a known answer, worded as a patient might, to test whether the UQM status separates trustworthy from untrustworthy results. The [explanation benchmark](explanation/README.md) compares language models that turn the conclusions of the UQM into text and checks whether the text reports them faithfully. Shared mapping, inference and evaluation functions live in `notebooks/shared`.

Use the existing project notebook environment. After external edits, reload open notebooks from disk and restart their kernels before running all cells. Keep datasets, configurations, outputs, and descriptions with their benchmark.
