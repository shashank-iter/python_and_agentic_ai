- Indexing Phase: Providing the data and indexing it
- Reterival Phase: Chatting with data and reterival

### Indexing Phase 
- Chunking the data: Splitting data into smaller parts (you can decide how to chunking it) : Chunking techniques
- Giving chunks to vector embedding models and create vector embedding
- Store vector embedding into Vector DB (stored chunk wise and meta data that what is page number, which paragraph it came from), you can store not only vectors but also the actual data and metadata in Vector DBs.

### Reterival Phase
- User's query is converted to vector embedding via an embedding model
- Vector Similarity Search is performed over Vector DB for the query embedding
- Only relevant documents are returned via Vector DB.
- Response fed to a chat agent to respond to user.