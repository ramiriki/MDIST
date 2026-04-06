# A COSA SERVONO I FILE??

docker-compose.yml --> avvia Elasticsearch
crawler.yml        --> dice al crawler cosa fare
run-crawler.ps1    --> comando per eseguire il crawler

Viene, quindi, rappresentato l’ambiente + configurazione, ma non la logica.

# PASSWORD ES
9JIpfr1eg3X4*om1JIH6

curl.exe -k -u elastic:9JIpfr1eg3X4*om1JIH6 https://localhost:9200


curl.exe -k -u elastic:9JIpfr1eg3X4*om1JIH6 https://localhost:9200/my_first_crawl/_search?pretty


# Far partire ES con Docker
Da PowerShell
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe" 
docker info
cd "C:\Users\ramin\OneDrive\Desktop\TUTTO\UNI\LM\1 ANNO\2 SEMESTRE\CRAWLING"
docker compose up -d elasticsearch   
--- docker logs -f elasticsearch + fermo con CTRL+C quando è pronto ---                       
curl.exe http://localhost:9200                                        
.\run-crawler.ps1                                               
curl http://localhost:9200/my_first_crawl/_search?pretty          

docker compose down

curl.exe http://localhost:9200/_cat/indices?v 
"per vedere indici nel Docker"

curl.exe -X DELETE http://localhost:9200/sklearn-crawl
"eliminare indice"

& "C:\Program Files\Docker\Docker\DockerCli.exe" -Shutdown        

# A cosa servono comandi sopra
fa partire Docker
controllo Docker
directory dove c'è docker-compose.yml
fa partire ES
controllo che sia partito
(
    fa crawling tramite file: run-crawler.ps1 --> crawler.yml
    controllo che sia runnato correttamente
)
chiudo Docker


# ALTRO
docker ps # controllo che docker stanno runnando






MODIFICARE crawler.yml per definire dominio, profondità, limiti, regole



https://www.elastic.co/guide/en/enterprise-search/current/crawler.html 

https://www.youtube.com/watch?v=yJQGo_nPRvE



docker run -d --name elasticsearch -p 9200:9200 \
  -e "discovery.type=single-node" \
  -e "xpack.security.enabled=false" \
  docker.elastic.co/elasticsearch/elasticsearch:8.17.2







  https://www.elastic.co/search-labs/blog/elastic-open-crawler-beta-release?utm_source=chatgpt.com 
  https://github.com/elastic/crawler/blob/main/README.md#step-1-verify-docker-setup-and-run-a-test-crawl
  











# RAGIONAMENTI E MOTIVI DELLE SCELTE
ElasticSearch supporta crawl con più domini e con entry points/crawl rules per dominio, ma se si volesse fare bisogna prestare attenzione:
- possibile che il crawler scopra pagine inutili o fuori focus;
- rischio di avere un grafo molto frammentato, rendendo PageRank meno interessante, perchè gran parte dei link      resta interna a ciascun sito e i collegamenti tra domini sono pochi;


Perchè crawlare da un solo dominio?
In questo modo, BM25 ha contenuto testuale coerente e PageRank può osservare un grafo di link interni abbastanza significativo. Ciò permette di capire l'effetto di BM25 e PageRank.
(Più sempliche, basta cambiare lista pagine di partenza su crawler.yml)



# POSSIBILE PAGINA DI PARTENZA (entry point)
https://scikit-learn.org/stable/user_guide.html

Perchè sceglierla:
                    - organizzato per argomenti (classification, regression…)
                    - pagine semanticamente ricche
                    - possibile creare query realistiche tipo “random forest parameters”, “cross validation sklearn”

Struttura:
            - struttura a primo impatto sembra gerarchica... quindi grafo è semplicemente un albero? (sarebbe poco interessante)
            - non solo, perchè sono presenti:
                                            - cross-link tra argomenti 
                                            - link see also, riferimenti ad altri moduli con connessioni verticali
                                            - molti link interni
            - si ottiene così un grafo fortemente connesso, con hub, authority e percorsi multipli

Quindi, onostante la struttura apparentemente gerarchica della documentazione, la presenza di numerosi cross-links e riferimenti interni induce una struttura di grafo fortemente connessa, rendendo applicabili algoritmi di ranking basati su link analysis come PageRank.


# crawler.yml
Come deve avvenire il crawling delle pagine??
Le principali caratteristiche da modificare nella configurazione del file sono:
- cosa crawlare
- quanto distante e quanto aggressivamente crawlare
- cosa mantenere e cosa escludere
- dove salvare i risultati
- come connettersi con ES

1. domains: definisce il sito da cui si crawla
    - url: https://scikit-learn.org # dominio di base, crawl da dentro questo sito
    - seed_urls: https://scikit-learn.org/stable/ # pagine iniziali, parte da qua e poi segue links (migliori seeds sono quelli centrali, con molti link e coerenti col topic)
    - sitemap_urls: https://scikit-learn.org/sitemap.xml # utile se il sito ce l'ha, aiuta per trovare immediatamente molti pagine scopribili, crawling più completo, riducono le dipendenze interne
    - crawl_rules: policy, type, pattern # si decide quali urls sono permessi o negati (per mantenere solo docs/tutorial/blog ed escludere login_pages/search_pages/tag_pages/archives/useless_section), evitando di crawlare materiale irrelevante
    - max_crawl_depth: n # quanti livelli di link il crawler segue dal link (se troppo elevato si rischia crawl troppo profondo, collezione rumorosa e pagine irrilevanti)
    - max_unique_url_count: 1000 # mantiene il crawl gestibile, evitandone l'esplosione in dimensione, limitando il nr totale di diversi URLs processati
    - exclude_tags: header, footer, nav, aside # dice al crawler di ignorare i testi dentro questi tags HTML
    -  extraction_rulesets: per estrarre campi strutturati dalle pagine (più avanzato)
    - output_sink, output_index, output_dir: per indicizzare i documenti direttamente in ES (e volendo anche in files locali)
    - elasticsearch: fondamentale se gli output vanno a ES
    - timeouts, politeness, robustness: influenzano comportamento del crawler, non la selezione


CUORE DEL PROBLEMA:
A. Topic and scope
    domains.url
    seed_urls
    sitemap_urls
B. Cleaning the crawl
    crawl_rules
    exclude_tags
C. Size control
    max_crawl_depth
    max_unique_url_count
D. Output/indexing
    output_sink
    output_index
    elasticsearch






“The graph is weakly connected across domains, therefore PageRank mainly captures intra-domain importance, with inter-domain influence induced by the teleportation mechanism.”








# PERCHè USARE PIù DOMINI DI RICERCA?
Con 2-3 domini grafo più interessante e PageRank più significativo. PageRank funziona meglio quando hai più domini o sottosezioni fortemente connesse. Questo crea: più varietà semantica (BM25 migliore) e più link cross-topic (PageRank più interessante).
Tutti e tre i siti usano documentazione simile, quindi: HTML pulito, sezioni ben collegate e poco rumore.
Crawl controllato: ogni dominio ha le sue crawl_rules e niente fuga verso blog, homepage strane, ecc.