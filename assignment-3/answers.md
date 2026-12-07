# Assignment 3

## The project

**BotPlexus**

* Live product: https://botplexus.com
* Code: https://github.com/Yeshwanthhhh2005/bot

A multi tenant no-code SaaS where a business uploads its FAQs and documents and
gets back a chatbot widget it can paste onto its website. React dashboard,
FastAPI backend, Neon Postgres with pgvector, OpenAI embeddings and GPT-4o.

## Three lines on why it is hard

1. It is multi tenant RAG, so every customer's chunks live in one table under
   one HNSW index, and filtered approximate nearest neighbour search is a real
   sharp edge. Filtering by tenant before the search means you are no longer
   using the index, filtering after it can leave you with almost nothing, and
   getting it wrong is not a quality bug but a cross tenant data leak.

2. The whole promise is "no ML expertise needed", which takes away every tuning
   knob. Chunk size, retrieval depth and prompt all have to work blind on
   whatever PDF a non technical user uploads, with no chance to tune per
   customer.

3. Quality cannot be measured globally, because every tenant has a different
   corpus and different questions, so there is no single evaluation set that
   tells me whether a change actually helped anyone.

## Longer explanation

### The tenant filtering problem

This is the one with real depth, so it is worth setting out properly.

HNSW works by building a graph over all the vectors and walking it to find
close neighbours. That is what makes it fast. The trouble starts when you add
`WHERE project_id = X`, and there are three options, none of them free:

* **Filter first.** Restrict to one tenant, then search. But the index was built
  over everything, so once you have filtered you are not walking that graph any
  more and you fall back to scanning.
* **Filter after.** Let the index return its global top k, then throw away
  everything belonging to other tenants. Fast, but if a customer owns 1% of the
  rows then a top 10 search might leave you with zero results.
* **One index per tenant.** Clean, and works well until you have a few hundred
  customers and a few hundred indexes to maintain.

What I would look at next is partitioning the chunks table by tenant so each
partition carries its own index, or keeping a shared index for the long tail of
small customers and partial indexes for the large ones. The point is that the
choice depends on the shape of the customer base, not on which option is best
in the abstract.

What makes this harder than an ordinary performance problem is that the two
things pull in opposite directions. Every optimisation that makes filtered
search faster works by searching fewer vectors, and every one of them has to be
proved not to reach a vector belonging to someone else. A retrieval bug here
does not show up as a slow page or a bad answer. It shows up as one customer's
internal documents being quoted back to another customer by a chatbot, with a
citation, in a convincing tone. That is why I treat the tenant filter as part of
the security model and not as a query optimisation, and why the test I care most
about is the one that asserts a search as tenant A can never return a chunk
belonging to tenant B.

### Why "no expertise needed" is the hard part

Making retrieval work well on one corpus is a tuning problem and it is
tractable. You look at what gets retrieved, you change the chunk size, you
measure again.

On a platform you cannot do any of that. The customer uploads a scanned PDF, or
a spreadsheet exported to CSV, or a 200 page handbook, and the pipeline has to
handle all of them with the same settings. Nobody is reading their logs.

I know exactly what this costs because I hit it on another project. I was using
500 token chunks with an embedding model that reads 256, so half of every chunk
was silently invisible to search. I only found it by measuring a long passage
against its own first 254 tokens and getting an identical vector. On a single
project I caught it. On a platform, that failure happens inside a customer
account and shows up as "the bot is not very good", which is the hardest kind of
bug report to act on.

### Why evaluation does not work the normal way

For a single RAG system you write a set of questions, mark the right answers,
and score changes against it.

Here each tenant has their own documents and their own questions, so there is no
shared ground truth. A prompt change that helps a legal firm's contract corpus
can hurt an e-commerce FAQ. What is left is proxy signals: response time, how
often the fallback answer fires, which questions get asked repeatedly, whether
retrieval returned anything above the score threshold. I log all of those per
project and show them on the dashboard, but they are proxies, not accuracy.

### Architecture

```
INGEST (runs in background after upload)

  upload (PDF / DOCX / CSV / TXT)
        |
        v
  parse and chunk
        |
        v
  embed with text-embedding-3-small (1536 dims)
        |
        v
  chunks table  ->  HNSW index on embedding column
  (project_id, document_id, text, embedding)


QUERY (per question from the widget)

  question + project_id
        |
        v
  embed question
        |
        v
  vector search, filtered to project_id   <-- the hard part
        |
        v
  build prompt within token budget
        |
        v
  GPT-4o
        |
        v
  answer + source filenames, logged to queries table
```

### Where it still has rough edges

Being straight about these rather than leaving them to be found.

* **Tenant filtering is the scaling limit.** Isolation is enforced correctly,
  but the shared HNSW index is the thing that will need rework first, for the
  reasons set out above. It is a scaling problem, not a correctness one.
* **Uploads sit on local disk** rather than object storage, which does not
  survive a redeploy cleanly.
* **Background tasks run in process.** Fine at the current volume, but parsing
  and embedding large uploads really wants a proper queue behind it.
* **The README has drifted** well behind the code, which is its own kind of
  debt on a project that other people are meant to be able to pick up.
