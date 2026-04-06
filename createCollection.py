from elasticsearch import Elasticsearch
import json

es = Elasticsearch("http://localhost:9200")

res = es.search(index="my_first_crawl", size=1000)
print(res)

docs = [hit["_source"] for hit in res["hits"]["hits"]]

with open("collection.json", "w", encoding="utf-8") as f:
    json.dump(docs, f, indent=2, ensure_ascii=False)