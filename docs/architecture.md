# Architecture Notes

## Why Redpanda here?
Redpanda keeps the Kafka API compatibility needed by Kafka clients and Kafka Connect, but it removes the extra ZooKeeper dependency for local development.

## Why still Kafka Connect?
Because the Neo4j Connector runs in Kafka Connect and uses connector configurations plus Cypher strategy mappings for writes.

## Why Neo4j for both graph and vectors?
That keeps graph traversal, business queries, and semantic retrieval in one place. It reduces data movement and simplifies the GraphRAG design.

## Why guardrails?
Text-to-Cypher is powerful, but it should never execute arbitrary write/admin Cypher. This project validates generated Cypher before it ever reaches Neo4j.
