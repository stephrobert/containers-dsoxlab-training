# Measure the delivery, not the local image cache

The product is generated and published at setup; its local tag is removed.
No delivery or checksum exists initially.

Five checks grade the delivery: the archive is present, its SHA-256 receipt
matches, it carries the configuration and every published layer under
`dsoxlab-air-gap:livree`, and, with the source registry stopped, the reloaded
image keeps exactly its layers and runs without network or pull.
Skopeo reads all archive blobs into a fresh directory before Docker is involved,
so pre-existing Docker layers cannot hide missing archive layers.
The offline trial uses only that directory, never a network reference.

The source registry is restored in a finally block; the imported trial tag and
temporary directories are removed. Cleanup targets only named lab objects and
owner-labeled images. The original Alpine and Registry images are retained.
Loopback HTTP is an intentional packaging fixture, not a TLS recommendation.
