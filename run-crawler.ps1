docker run --rm `
  -v "${PWD}\crawler.yml:/config/crawler.yml" `
  docker.elastic.co/integrations/crawler:latest `
  jruby bin/crawler crawl /config/crawler.yml