# The RAG Pattern

Retrieval-Augmented Generation (RAG) is a design pattern with three steps: Retrieve,
Augment, Generate. First you retrieve the passages most relevant to the user question
from your own document collection. Then you augment the model prompt by inserting those
passages as context. Finally the model generates an answer grounded in that context.

## Why RAG

A language model only knows what it saw during training. RAG lets it answer questions
about private or recent documents without retraining. Because answers are grounded in
retrieved text, hallucinations drop sharply and the system can cite its sources.

## Chunking

Documents are split into chunks before indexing, typically one to three paragraphs each,
around 500 to 1000 characters. Chunks that are too large dilute the embedding and waste
context window; chunks that are too small lose the surrounding meaning. A small overlap
between neighbouring chunks, roughly 10 to 15 percent, prevents sentences from being cut
at a bad point.

## Embeddings and vector search

An embedding model converts text into a numeric vector that captures meaning. Similar
texts produce vectors that point in similar directions. Retrieval works by embedding the
question and comparing it against stored chunk vectors with cosine similarity, then
taking the top K results. For a few thousand chunks, brute-force comparison in memory is
fast enough; beyond that a dedicated vector index becomes worthwhile.

## Prompt engineering for Q&A

The system prompt should instruct the model to answer only from the supplied context, to
say it does not know when the context is insufficient, and to cite the source file name.
This single instruction is the main defence against fabricated answers.