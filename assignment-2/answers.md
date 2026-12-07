# Assignment 2

## 1. Self rating

| Area | Rating |
|---|---|
| LLM | A |
| Deep Learning | B |
| AI | B |
| ML | B |

(A = can code independently, B = can code under supervision, C = little or no
understanding)

To be straight about where the line falls: I can build and ship LLM
applications on my own, which is what the A is for. On deep learning and ML I
work confidently with models as components, embeddings, encoders, gradient
boosted rankers, but I have not designed and trained architectures from scratch
without guidance, so B is the honest answer rather than A.

## 2. Key architectural components of an LLM based chatbot

I have built this twice, once as a hosted product (BotPlexus) and once as a
fully offline agent, so this is written from what I actually had to build rather
than from a diagram.

There are seven parts.

**Orchestration layer.** The piece that sits between the user and the model. It
owns the session, routes the request, and decides whether this particular turn
needs retrieval, a tool call, or just a direct answer. In BotPlexus this is the
query route, which looks up the project config, runs retrieval, and then calls
the model.

**Prompt and context assembly.** The system prompt, the conversation history and
the retrieved chunks all have to be packed into a fixed token budget. Most of
the answer quality comes from this step and so do most of the bugs. In my
offline agent I had a bug where I labelled context blocks [1], [2] and the model
confused them with clause numbers in the documents, so it gave correct answers
with citations pointing at the wrong file. Renaming them to [S1], [S2] fixed it.
That is the kind of thing you only find by running it.

**Memory.** Short term memory is just the message history inside the context
window. Long term memory is a separate problem and needs a real decision: either
summarise older turns, or store them and retrieve them like any other document.
In the offline agent I deliberately did not feed earlier turns back into
retrieval, because it made the citations untrustworthy and citations were the
point of that project.

**Retrieval (RAG).** This is two pipelines, not one, and that is the part people
miss. Offline you load documents, chunk them, embed them and index them. Online
you embed the question, search, rerank, and build the context. They run at
different times and fail in different ways.

One thing I got wrong and had to fix: I was using 500 token chunks with an
embedding model that only reads 256 tokens. The model silently truncates, so
half of every chunk was invisible to search and nothing warned me. I measured it
directly, a 900 token passage and its own first 254 tokens produced the same
vector. Chunk size has to be checked against the encoder window.

**Model gateway.** One place that wraps the provider instead of API calls spread
all over the code. That gives you a single place for retries, streaming, model
swaps, and token and cost accounting. In BotPlexus this also caps context length
so the prompt cannot blow past the model limit.

**Tools and function calling.** The loop where the model asks for an action,
your code runs it, and the result goes back into the conversation. This is the
difference between a chatbot and an agent.

**Guardrails and evaluation.** Input validation, output checking, and some way
to tell whether a change made things better or worse. This is also where the
security surface sits, and it is wider than it first looks. Prompt injection is
the obvious one, where instructions hidden inside an uploaded document try to
override the system prompt, which matters a lot when the documents are uploaded
by customers rather than written by me. Beyond that there is what ends up in the
logs, because logging the full prompt means logging whatever personal data was
in the retrieved chunks, and there is the question of whether retrieval can
reach content the current user is not entitled to see. In the offline agent I
used three independent layers to decide when to refuse: a retrieval score gate
before any model call, a marker the model emits when the context is not enough,
and a grounding check that verifies every number in the answer appears in the
retrieved text. They catch different failures, which is why one layer is not
enough.

High level flow:

```
user question
     |
     v
orchestrator  ---> retrieval (embed, search, rerank)
     |                      |
     |<---------------------+
     v
build prompt (system + history + context)
     |
     v
model gateway ---> LLM
     |
     v
check output, log, stream back
```

## 3. Vector databases

### What they are

An embedding model turns text into a vector of a few hundred numbers, arranged
so that things with similar meaning end up close together. To find relevant
text you find the nearest vectors to your question vector.

The problem is that comparing against every vector is linear, so it stops
working as the collection grows. Vector databases solve this with an approximate
nearest neighbour index, usually HNSW, which is a graph you can walk to find
close vectors quickly. You give up a small amount of recall and get a very large
amount of speed. On top of that they add the things you need in production:
storing metadata next to the vector, filtering on it, and hybrid search that
combines keyword matching with vector similarity.

Worth saying that "vector database" covers three different kinds of thing:

| Kind | Example | What it gives you |
|---|---|---|
| Library | FAISS | Just the index. No persistence, no filtering, no server |
| Extension | pgvector | Vectors inside a database you already run |
| Dedicated server | Qdrant, Milvus, Weaviate | Purpose built, scales furthest |

### The problem I will use

This is not hypothetical, it is what I built. BotPlexus is a multi tenant SaaS
where a business uploads its FAQs and documents and gets a chatbot widget for
its website. Each customer is a separate project. Documents get parsed, chunked,
embedded with text-embedding-3-small (1536 dimensions) and stored, then user
questions are answered by retrieving the closest chunks and passing them to
GPT-4o.

The requirements that mattered:

* a few million chunks at most, across all customers
* every search has to be filtered to one customer, always
* I needed the vectors next to the relational data (projects, documents, query
  logs) because the dashboard joins across all of it
* small team, so running another piece of infrastructure was a real cost

### What I chose and why

I chose **pgvector** on Neon Postgres.

The main reason is that it is not a separate system. The chunks table holds the
embedding column alongside the project id, the document id and the text, so
filtering to one customer is a WHERE clause and the analytics dashboard can join
queries to documents to projects in normal SQL. One database, one connection
string, one backup. A dedicated vector database would have meant keeping two
stores in sync and writing the join logic in application code.

The second reason is scale. pgvector is the sensible default below roughly 10
million vectors, and I am well inside that. At that size the performance
difference against a dedicated database is not what decides the product.

I create an HNSW index on the embedding column at startup, which pgvector
supports from 0.5 onwards. If the extension is older the code logs a warning and
carries on, search still works, it is just slower.

### Where it breaks, and what I would move to

The honest limit is the one I am closest to. Every customer's chunks share one
table and one HNSW index, and filtered approximate search is awkward. HNSW
builds its graph over all the vectors, so filtering to one tenant before the
search means you are no longer using the graph, and filtering after it means the
global top k might contain almost nothing belonging to that customer. For now
the collections are small enough that this is not hurting, but it is the thing
that will break first.

If I outgrew it:

| Situation | Choice | Reason |
|---|---|---|
| Past 10 to 50 million vectors, need fast filtered search | Qdrant | Open source, built for payload filtering, good latency |
| Need keyword and vector search fused properly | Weaviate | Hybrid search is native rather than bolted on |
| Billions of vectors | Milvus | Built for that scale, GPU support |
| No one to run infrastructure | Pinecone | Fully managed, no ops |

The migration cost from pgvector is a few million rows, not a rewrite, which is
part of why starting there was the right call.

One thing worth saying about this choice that is easy to miss. In a multi tenant
system the vector store is a security boundary, not just a performance one. If
the filter on a search is wrong, the failure is not a slightly worse answer, it
is one customer's documents appearing in another customer's chatbot. Keeping the
vectors in Postgres helps here, because the tenant filter is an ordinary SQL
predicate on the same row as the data, rather than a separate index I have to
keep in step with the permission model by hand.

One more note on why I did not use a vector database for my offline document QA
project. That one had to run with no internet and no server process at all, so I
used FAISS directly with a flat index. On 55 chunks a flat index is exact
search, so there is nothing to approximate and nothing to tune.
