# Adversarial reviews of the design documents, 2026-12-30

One folder per design document in `docs/design/`. Each holds the
review's report (`report.md`) and the scratch scripts it ran, so that
the numbers the documents now cite from these reviews can be checked.

How the reviews were made, following Cho's working rules: for each
document a fresh Claude agent, not the one that wrote the document, was
given only the document, the sources it cites and the code it depends on,
and asked to break it, backing every objection with a counterexample, a
number and the command that produced it, or a quotation. Each document's
section "Adversarial review (2026-12-30)" lists what its review found and
where each finding went: fixed in the document, filed as an issue, or not
taken up with the reason. This is still Claude checking Claude: a review
can share the author's blind spots, and it does not replace review by Cho.

The scripts are scratch work, kept as they were run, not tools: they ran
on sonore 0.11.0 from a checkout at `/home/user/sonore-sketch`, some read
or write files under `/tmp`, and some timings were taken on a shared,
loaded machine (each report says where). Run them from the repository's
root, for example `python docs/design/reviews/2026-12-30/bands/level_iter.py`,
adjusting a path where a script names one. Numbers that a design decision
rests on belong in a script in `tools/`; moving them there is left to the
issues and changes that act on these findings.
