# SQLite as a Local Vector Store

SQLite is a serverless, self-contained SQL database engine. The whole database lives in
one file, there is no separate server process to install or administer, and it is the
most widely deployed database engine in the world. Python ships with the `sqlite3`
module built in, so no extra dependency is needed.

## Schema for this project

The project uses a single table called `chunks` with the columns id, source,
chunk_index, content, embedding, dim and created_at. The source column stores the
original file name so answers can cite it. The dim column records the vector length,
which makes it possible to detect when the embedding model has changed.

## Storing vectors

Embeddings are stored as float32 BLOBs produced by numpy's tobytes method, and read back
with numpy.frombuffer. This is smaller and faster than serialising the vector to JSON
text. Because the dimension is stored alongside the blob, a mismatch can be caught
before a broken similarity search is attempted.

## Re-indexing

Whenever documents change or the embedding model is swapped, the table must be rebuilt
by running the ingest script again. Mixing vectors from two different embedding models
in one table makes similarity scores meaningless.