---
title: Embeddings
summary: Turning text into vectors so similar meaning lands nearby, and knowing what that buys and costs.
description: Turning text into vectors so similar meaning lands nearby, and knowing what that buys and costs.
diataxis: explanation
audience: developer
concept: embeddings
tags: [ai, core]
---

# Embeddings

*Turning text into vectors so similar meaning lands nearby, and knowing what that buys and costs.*

`core` · difficulty 2 · 4h

> Turning content into vectors so it can be searched by meaning, a core step of any RAG pipeline.

**Prerequisites:** [Chunking strategies](chunking.md)

**Leads to:** [Vector stores and hybrid search](vector-stores.md)

## What it is

A function from text to a fixed-length list of numbers, trained so that text
with similar meaning produces vectors that are close together. Closeness is
usually cosine similarity, which is the cosine of the angle between two
vectors.

That is the whole idea. Everything interesting is in what "similar meaning"
turns out to mean in practice, which is not always what you want.

## Overview

Keyword search fails when the reader and the author use different words. A
developer asks why responses are slow; the page that answers says to lower the
batch size and never mentions slowness. Embeddings exist to close that gap. They
map text to points in a space where nearness tracks meaning, so a question and
its answer can match without sharing a term. Every dense retrieval step in a
[RAG](rag.md) pipeline runs on them.

**The idea grew from words to passages.** Word2vec, published by Mikolov and
colleagues in 2013, showed that vectors learned from large text
collections capture useful relations between words. Sentence-BERT, from Reimers
and Gurevych in 2019, adapted a transformer so that whole sentences could be
embedded once and compared cheaply with cosine similarity. Dense Passage
Retrieval, in 2020, showed that a dual encoder trained on questions and passages
could beat a strong BM25 baseline on open-domain question answering. Modern
embedding models, hosted or local, are descendants of that last step.

**The system has a few moving parts, and they trade speed against accuracy.** A
bi-encoder embeds queries and documents separately, so documents can be embedded
once at ingestion and stored in a [vector store](vector-stores.md); at query
time only the question is embedded. A cross-encoder reads the query and a
document together and scores them, which is more accurate and cannot be
precomputed, so it is used as a reranker over a short candidate list.
Dimensions, normalization and the model's context window decide what each vector
costs to store and how much of a chunk it actually reads.

**Embeddings are compared with lexical search, and the honest answer is that
each covers the other's blind spot.** BM25 matches exact terms and explains
itself, and it misses paraphrase. Embeddings catch paraphrase and blur exactly
the details developer questions hinge on: identifiers, version numbers and
polarity. That is why the practical pattern for documentation is hybrid search
with a reranker, not a choice between the two. Learned sparse models and
multi-vector models sit between the poles, and they are worth knowing as names
more than as defaults.

**There is no best model in general.** The MTEB benchmark, which spans many
tasks, datasets and languages, found that no single embedding method led on all
of them. Leaderboard rank therefore says little about how a model behaves on
your corpus, with your readers' vocabulary and your product's identifiers. A
small model scored against your own questions is a better guide than a large one
chosen from a chart.

**The limits are structural rather than temporary.** A similarity score has no
explanation attached, so when retrieval is wrong you cannot ask the vector why.
Scores are not comparable across queries, so a fixed threshold misbehaves. Text
past the model's context window is dropped without warning. And vectors from
different models, or different versions of one model, cannot be compared, so the
model is a dependency of the index in the way a schema is a dependency of a
database.

**For documentation work, embeddings matter because they decide which page an
assistant reads, and because writers can influence them.** The gap embeddings
close is the gap between how readers phrase things and how authors do. Writing
headings and summaries in the reader's words narrows that gap for every
retriever at once, lexical or dense, and it does not break when a model is
upgraded. Understanding embeddings well enough to diagnose a wrong match is what
lets a docs team tell a content fix from an engineering one;
[chunking](chunking.md) and [retrieval evaluation](retrieval-evaluation.md) are
the next steps in that diagnosis.

## How this applies to your role

You may never be asked to choose an embedding model, but you will own content
that goes through one. There is no [RAG](rag.md) pipeline without an embedding step.

What makes this `core` rather than a detail is that embeddings are where
**documentation people usually stop understanding their own system.** The
chunker is readable code. The vector store is a database. The embedding model is
a black box that turns text into 1,536 numbers, and the temptation is to treat
it as magic and move on. That is how you end up unable to explain why your
[assistant](ai-assistants.md) returned the wrong page.

On a Tuesday it is a diagnosis. An assistant answered a question about
*deprecating* a flag using the page about *adding* one. Lexical search would
never have made that mistake, because the words differ. The embedding made it
because the two pages are semantically adjacent: same subject, same vocabulary,
opposite instruction. **Embeddings capture topic much better than they capture
polarity**, and knowing that is the difference between fixing it and blaming the
model.

## The golden path

Embed a small corpus with a real model, see where similarity helps, and find a
case where it fails. Forty minutes.

!!! warning "This one needs network access"
    Steps 2 to 4 download model weights from `huggingface.co` on first run,
    roughly 90 MB. Unlike every other golden path in this guide, it will not
    run in an environment that blocks that host, and the author verified the
    arithmetic in step 0 rather than the model steps for exactly that reason.
    If you are behind a restrictive proxy, do step 0 here and steps 2 to 4 on
    a machine with access.

**Step 0: confirm the one piece of arithmetic that matters**

Everything in this page rests on cosine similarity equaling a dot product once
vectors are normalized. That is checkable with no model and no network, and it
is worth seeing once so the rest stops being magic.

```bash
mkdir -p embed-drill && cd embed-drill
python3 - <<'PY'
import math

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(v):
    return math.sqrt(dot(v, v))

def cosine(a, b):
    return dot(a, b) / (norm(a) * norm(b))

def unit(v):
    n = norm(v)
    return [x / n for x in v]

a = [3.0, 1.0, 0.0, -2.0]
b = [1.5, 0.5, 1.0, -1.0]

print(f"cosine(a, b)            = {cosine(a, b):.6f}")
print(f"dot(unit(a), unit(b))   = {dot(unit(a), unit(b)):.6f}")
print(f"identical?                {abs(cosine(a, b) - dot(unit(a), unit(b))) < 1e-12}")
print()
print(f"norm of a unit vector   = {norm(unit(a)):.6f}")
print(f"cosine(a, a)            = {cosine(a, a):.6f}   (a vector is identical to itself)")
print(f"cosine(a, [-x for x in a]) = {cosine(a, [-x for x in a]):.6f}   (opposite direction)")
PY
```

That is why many vector stores normalize at write time, or do it for you when
you choose cosine: it turns similarity
into one multiply-add per dimension, with no division and no square roots at
query time.

**Step 1: install a local embedding model**

```bash
# still in embed-drill from step 0
python3 -m venv .venv && source .venv/bin/activate
pip install --quiet "sentence-transformers>=3.0"
python -c "import sentence_transformers; print(sentence_transformers.__version__)"
```

`all-MiniLM-L6-v2` is 384 dimensions, runs on a CPU in milliseconds, and needs
no API key. Good enough to learn on and good enough for a lot of production
documentation search.

**Step 2: embed the chunks and look at the actual numbers**

```bash
cat > embed.py <<'PY'
"""Embed a handful of documentation chunks and inspect the result."""
import json

from sentence_transformers import SentenceTransformer

CHUNKS = [
    "Set batch_size on the client. The default is 32.",
    "If latency matters, use a batch size of 1 or 2.",
    "Size memory for peak load, not for startup.",
    "Run pip install widget to install the CLI.",
    "Exit code 2 means the arguments were invalid.",
    "Exactly-once delivery requires distributed transactions.",
]

model = SentenceTransformer("all-MiniLM-L6-v2")
vectors = model.encode(CHUNKS, normalize_embeddings=True)

print(f"model dimensions: {vectors.shape[1]}")
print(f"one vector, first 8 of {vectors.shape[1]}:")
print(f"  {[round(float(x), 4) for x in vectors[0][:8]]}")
print(f"norm after normalisation: {float((vectors[0] ** 2).sum()) ** 0.5:.4f}")

with open("vectors.json", "w") as f:
    json.dump({"chunks": CHUNKS, "vectors": vectors.tolist()}, f)
print(f"\nwrote {len(CHUNKS)} vectors")
PY
python3 embed.py
```

Normalizing at encode time is worth understanding: once every vector has length
1, cosine similarity is just the dot product, which is one multiply-add per
dimension and no division. Many vector stores do this for you.

**Step 3: see what similarity actually ranks**

```bash
cat > search.py <<'PY'
"""Rank chunks against queries by cosine similarity."""
import json

from sentence_transformers import SentenceTransformer

data = json.load(open("vectors.json"))
chunks, vectors = data["chunks"], data["vectors"]

model = SentenceTransformer("all-MiniLM-L6-v2")

QUERIES = [
    "my p99 latency is too high",          # shares one word with the answer
    "how do I install it",
    "it ran out of memory in production",
    "what does the argument error mean",
]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


for query in QUERIES:
    q = model.encode([query], normalize_embeddings=True)[0].tolist()
    scored = sorted(
        ((dot(q, v), c) for v, c in zip(vectors, chunks)), reverse=True
    )
    print(f"\nQ: {query}")
    for score, chunk in scored[:2]:
        print(f"   {score:.3f}  {chunk}")
PY
python3 search.py
```

Look at the first query. "my p99 latency is too high" shares **one word**,
"latency", with "If latency matters, use a batch size of 1 or 2", and it ranks
first on meaning rather than overlap. That is what embeddings buy, and lexical
search cannot do it.

**Step 4: find where it fails, which is the part worth your time**

```bash
cat > failure.py <<'PY'
"""Two failure modes that matter for documentation.

Neither is a bug. Both are consequences of what the training objective
rewards, and both are invisible unless you look for them.
"""
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def similarity(a, b):
    v = model.encode([a, b], normalize_embeddings=True)
    return float(sum(x * y for x, y in zip(v[0], v[1])))


print("=== 1. negation and polarity ===")
pairs = [
    ("Enable the cache with cache=True.",
     "Disable the cache with cache=False."),
    ("This flag is supported in version 2.",
     "This flag is deprecated in version 2."),
    ("Retries are safe because writes are idempotent.",
     "Retries are unsafe because writes are not idempotent."),
]
for a, b in pairs:
    print(f"  {similarity(a, b):.3f}  opposite instructions")
    print(f"         {a}")
    print(f"         {b}")

print("\n=== 2. exact identifiers ===")
checks = [
    ("max_memory_gb", "max_memory_mb"),
    ("widget-server", "widget-client"),
    ("error code 2", "error code 3"),
]
for a, b in checks:
    print(f"  {similarity(a, b):.3f}  {a!r} vs {b!r}")

print("\nHigh scores in both sections are the problem, not the reassurance.")
PY
python3 failure.py
```

**What you built.** A working embedding search, a demonstration of the thing it
does that lexical search cannot, and two measured failure modes.

Run step 4 and read the numbers before continuing, and do not take this page's
word for the result. The expected finding is that opposite instructions score
high, often above 0.8, and that `max_memory_gb` against `max_memory_mb` scores
very high. **Those similarities are the reason
[hybrid search](vector-stores.md) exists**, and the reason a documentation
corpus should never rely on embeddings alone: a version number, a flag name and
a negation are exactly the things a developer's question turns on, and exactly
the things embeddings blur.

The numbers are not quoted here on purpose. They vary by model, and a page that
printed them would be asserting a result the reader should measure on their own
vocabulary. Step 1 of "Putting it into practice" below is where that matters.

## Reference

### Vocabulary

| Term | Meaning |
|---|---|
| Embedding | The vector produced from a piece of text |
| Dimensions | Length of the vector. 384 to 3,072 typical |
| Cosine similarity | Cosine of the angle between vectors, in [-1, 1]. The usual metric |
| Dot product | Equals cosine similarity when both vectors are normalized |
| Normalization | Scaling a vector to length 1, so similarity is one dot product |
| Bi-encoder | Query and document embedded independently. Fast, indexable |
| Cross-encoder | Query and document scored together. Accurate, cannot be pre-indexed |
| Reranker | Usually a cross-encoder, applied to the top k from a fast search |
| Context window | Maximum tokens the model embeds. Text beyond it is truncated silently |

### Choosing a model

| Consideration | What to look at |
|---|---|
| Dimensions | More is not better. 384 is often enough and is four times cheaper to store |
| Context window | Must exceed your largest chunk, or the tail is silently dropped |
| Asymmetric support | Some models embed queries and documents differently; use the prefixes they ask for |
| Local or hosted | Local means no key, no per-call cost, and no data leaving. Hosted means less to run |
| Reproducibility | Pin the version. A model update silently changes every vector you have stored |

That last row causes real incidents. A hosted model updated under you makes new
vectors incomparable with stored ones, and the symptom is retrieval quality
degrading for no visible reason.

### What embeddings are good and bad at

| Good at | Bad at |
|---|---|
| Paraphrase: "latency too high" finding "use 1 or 2" | Negation: supported against deprecated |
| Synonyms: "repo" finding "repository" | Exact identifiers: `max_memory_gb` against `max_memory_mb` |
| Vocabulary mismatch between reader and author | Numbers and versions: "2.4" against "2.3" |
| Topic similarity | Polarity: enable against disable |
| Short queries with no keyword overlap | Rare terms that appear once in the corpus |

**The right column is most of what a developer question is made of.** This table
is the single most useful thing on this page.

### The practical consequences

| Consequence | What to do |
|---|---|
| Embeddings alone will confuse opposites | [Hybrid search](vector-stores.md): combine with BM25 |
| Identifiers need exact matching | Keep a lexical index; never go vector-only |
| Chunks longer than the context window are truncated | Cap chunk size below it, deliberately |
| A model change invalidates your index | Pin the version; re-embed on purpose, never by surprise |
| Similarity scores are not comparable across queries | Never threshold on an absolute score |

### Cost, concretely

For a 5,000-page corpus at roughly 8 chunks per page:

| Item | Scale |
|---|---|
| Chunks | ~40,000 |
| Storage at 384 dimensions, float32 | ~60 MB |
| Storage at 1,536 dimensions, float32 | ~245 MB |
| Local embedding on a CPU | minutes, free |
| Hosted embedding | cents to a few dollars, once |
| Re-embedding on every commit | the thing [stable chunk ids](chunking.md) prevent |

Embedding is cheap. **Re-embedding carelessly is what costs**, which is why
chunk identity is a design decision rather than an implementation detail.

## Building it for real

The golden path embeds a few chunks with one small model on one machine and
inspects the similarities by hand. A production index holds tens of thousands of
chunks, outlives several model releases, serves readers in more than one
language and sometimes holds content that must not leave the building. These are
the questions that come with that, with the answer this guide would give.

**Model choice: how do you pick one?** Shortlist two or three models that fit
your constraints on hosting, language and context window, then score each on
your own question set with [retrieval evaluation](retrieval-evaluation.md).
Choose the smallest one within a point or two of the best. Public leaderboards
decide the shortlist, never the winner.

**Pinning: what stops the model changing under you?** Record the exact model
name and version with every index, and refuse to query an index with a different
model. For hosted models, use versioned model identifiers rather than aliases
that can move. A model upgrade is a planned migration, not a dependency bump.

**Migration: how do you move to a new model?** Re-embed the whole corpus into a
new index alongside the old one, run the evaluation set against both, and switch
readers only when the new index wins. Keep the old index until the new one has
served real traffic for a while. Mixing vectors from two models in one index is
never acceptable, even briefly.

**Truncation: how do you know a chunk was cut off?** Count tokens with the
model's own tokenizer at ingestion and fail or split any chunk that exceeds the
context window. Report the longest chunks per run. Silent truncation is the
commonest embedding bug that no one notices, because the vector still looks
fine; the cap belongs in the [chunker](chunking.md).

**Query and document handling: are they embedded the same way?** Only if the
model says so. Many retrieval models expect different prefixes or instructions
for queries and for documents, and skipping them costs accuracy quietly. Put the
prefixes in configuration next to the model name, and test that both ingestion
and query code read the same configuration.

**Languages: what about localized docs?** Use a multilingual model if readers
ask in one language and the answer exists only in another; otherwise index each
locale separately with a model suited to it and filter on locale. Evaluate each
language with its own questions, because a model strong in English can be weak
elsewhere; see [localization](localization.md).

**Privacy and cost: hosted or local?** Local for anything that is private,
regulated or partner-only, because a hosted model sees every chunk and every
query. Hosted is fine for public docs when it saves the team running inference.
Either way, embedding is cheap and re-embedding everything on every commit is
not, so incremental ingestion keyed on content hashes is the real cost control.

**Monitoring: how do you notice embedding problems in production?** Run the
golden question set on a schedule, track recall over time, and alert on drops.
Log queries that return low-similarity results or lead to refusals, and review
them in [search log analysis](search-log-analysis.md); a cluster of misses with
one shared identifier usually means lexical search needs to carry that query.

## Explaining it to your team

**How to explain it.** Lead with the failure modes, because
everyone can describe what embeddings do and far fewer can say where they break.
"They buy you paraphrase matching, so a question about high p99 latency finds a
chunk that never says 'p99' or 'too high'. What they do not buy is polarity
or exact identifiers: 'supported in version 2' and 'deprecated in version 2'
embed close together, and `max_memory_gb` and `max_memory_mb` are nearly
identical vectors. Since developer questions turn on exactly those things, I
would not ship vector-only search over a documentation corpus."

**The follow-up is "so which model and how many dimensions",** and the useful
answer resists the premise. Start with a small local model, because it is free
and fast enough to iterate with, and let an
[evaluation set](retrieval-evaluation.md) tell you whether a bigger one helps.
More dimensions cost storage and latency on every query forever; the gain is
usually small on a documentation corpus and is sometimes zero. The point is that
this is a measurable question and should not be answered from a blog post.

**The tradeoff to name.** Adding embeddings makes retrieval better at the
queries you cannot anticipate and worse at being debuggable. A BM25 result is
explainable: these terms matched, with these weights. A vector result is a number
with no account of itself, and when it is wrong the only available fix is
changing the inputs and hoping. That loss of debuggability is a real cost in a
documentation system, where you will be asked *why* the assistant said something.

**One sharper point.** The strongest observation is that **embeddings fix a problem
documentation teams can also fix with writing.** The gap embeddings close is
between the reader's vocabulary and the author's. You can also close it by
writing summaries and headings in the reader's words, which is free, improves
the page for humans, helps lexical search too, and does not degrade when a model
is updated. Embeddings are the right tool when you cannot anticipate the
vocabulary; they are an expensive substitute for writing when you can. Saying
that to a team about to buy a bigger model lands well, because it is the
documentation-specific insight rather than the generic ML one.

## Putting it into practice

**The work product.** A working local embedding search and a measured table of its
failure modes on your own corpus's vocabulary.

**Three things to do, in order:**

1. **Run the golden path, especially step 4.** Then redo step 4 with
   **identifiers from your own product**: your flag names, your version numbers,
   your enable/disable pairs. The numbers are usually worse than the generic
   examples and far more useful.
2. **Find a real confusion.** Embed your corpus, query it with ten real
   questions, and find one case where a semantically adjacent chunk beats the
   correct one. That single example is the whole argument for hybrid search.
3. **Pin the model version and write down why.** One line in a README about a
   model update invalidating a stored index saves the next person a week of
   confusion.

**How to tell it is working.** A measured table showing whether your product's own
flag names embed nearly identically, and a recorded decision about vector-only
search based on it. That is the difference between testing the tool and
adopting it.

### How this would be demonstrated elsewhere

None of the model steps on this page were run; only the arithmetic in step 0
was. This environment has no model access and the
package network allows registries only, so no weights can be fetched. What
follows is what the demonstration needs, what you would run, and what you would
see, so that the gap is a specification rather than an absence.

**What you need.** A machine with roughly 2 GB free and any sentence-embedding
model small enough to run on CPU; a 384-dimension MiniLM-class model is the
usual choice and takes a few hundred megabytes. No GPU. No API key, if the model
is local. The whole demonstration is about one afternoon.

**What you would run.** Embed every heading-bounded chunk of a corpus you own,
then embed a set of real reader questions, then score each question against
every chunk by cosine similarity and record where the correct chunk ranked.

```python
vectors = model.encode([chunk.text for chunk in chunks], normalize_embeddings=True)
query = model.encode([question], normalize_embeddings=True)
scores = vectors @ query.T          # cosine, because both are normalised
```

**What you would see, and what each number means.**

| Observation | Rough magnitude | What it tells you |
|---|---|---|
| Cosine between a chunk and a paraphrase of it | 0.75 to 0.9 | The model is doing its job |
| Cosine between two unrelated chunks | 0.1 to 0.4, rarely near 0 | Why a raw similarity threshold is a bad filter |
| Cosine between `--dry-run` and `--no-commit` | 0.8 or higher | The failure this page is really about |
| Cosine between a question and its answer chunk | Often *lower* than between two chunks | Questions and statements are different registers |
| `hit@1` against a lexical baseline | Better on paraphrases, worse on exact names | Why hybrid search exists |

The fourth row is the one that surprises people and the reason an evaluation
set matters more than a model choice: a question is phrased unlike its answer,
so the nearest neighbor of a question is often another question.

**The measurement that justifies the page's claim.** Take fifteen of your own
product's flag, field or endpoint names, embed them, and print the pairwise
similarity matrix. On most corpora you will find several pairs above 0.85 whose
meanings are opposites, because they share surrounding vocabulary and differ by
one token the tokenizer barely registers. That table is the artifact. The
conclusion that follows, that you would not ship vector-only retrieval over a
corpus whose distinguishing terms are near-identical, is the judgment the table
buys you.

**How you would know it had failed rather than surprised you.** Three
signatures. A raw dot product treated as cosine, on vectors that were never
normalized, gives scores outside [-1, 1] or uniformly high ones, so check that
the norms are 1.0 before believing any score. A model loaded with the wrong pooling returns near-identical vectors for
every input, which shows up as a similarity matrix that is uniform rather than
merely high. And if `hit@1` is at chance level, the chunk order and the vector
order have come apart, which is an indexing bug rather than a model result.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Efficient Estimation of Word Representations in Vector
  Space](https://arxiv.org/abs/1301.3781), Tomas Mikolov, Kai Chen, Greg Corrado
  and Jeffrey Dean, 2013. The word2vec paper. Read the introduction for the idea
  that meaning can be learned as geometry; the architectures are history now.
- [Sentence-BERT: Sentence Embeddings using Siamese
  BERT-Networks](https://arxiv.org/abs/1908.10084), Nils Reimers and Iryna
  Gurevych, 2019. The paper that made sentence embeddings cheap to compare, and
  the clearest explanation of why bi-encoders can be indexed and cross-encoders
  cannot.
- [Dense Passage Retrieval for Open-Domain Question
  Answering](https://arxiv.org/abs/2004.04906), Vladimir Karpukhin et al., 2020.
  The evidence that a trained dual encoder can outperform BM25 on question
  answering, and the template most retrieval embeddings still follow.
- [MTEB: Massive Text Embedding Benchmark](https://arxiv.org/abs/2210.07316),
  Niklas Muennighoff, Nouamane Tazi, Loïc Magne and Nils Reimers, 2022, revised 2023.
  The benchmark behind most model leaderboards, and its own finding that
  no single model wins everywhere. Read it before trusting a leaderboard.
- [SentenceTransformers Documentation](https://sbert.net/), Hugging Face
  (undated). The practical library for local embedding and cross-encoder
  reranking, with guides to semantic search and retrieve-and-rerank pipelines.

## Related

- [Chunking strategies](chunking.md), what gets embedded
- [Vector stores and hybrid search](vector-stores.md), where the vectors live and how to fix the gaps
- [RAG pipelines](rag.md), the assembly this is one stage of
- [Retrieval evaluation](retrieval-evaluation.md), how to settle the model question with data
