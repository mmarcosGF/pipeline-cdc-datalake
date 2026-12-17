# Pipeline CDC para Data Lake (Debezium + Kafka + PyFlink + Alarik)

Este projeto implementa um pipeline de captura de alterações em tempo real (**CDC**) a partir do PostgreSQL até à camada **Bronze** de um Data Lake S3-compatível (**Alarik**).

## Arquitetura
`PostgreSQL` -> `Debezium (Kafka Connect)` -> `Apache Kafka` -> `PyFlink` -> `Alarik (S3 / Bronze)`

## Estrutura do Projeto
- `sql/`: Scripts de criação da tabela `public.clientes_lake` e configuração de replicação lógica.
- `scripts/`: Script Python (`gerar_dados.py`) para carga de dados fictícios com Faker.
- `debezium/`: Configuração JSON do conector PostgreSQL.
- `flink/`: Job PyFlink (`g1_pipeline.py`) para ingestão em streaming no bucket `datalake`.

## Como Executar
1. **Base de dados e carga inicial:**
   ```powershell
   Get-Content .\sql\01_tabela.sql | docker exec -i postgres psql -U admin -d postgres
   Get-Content .\sql\02_replicacao.sql | docker exec -i postgres psql -U admin -d postgres
   pip install psycopg2-binary faker
   python .\scripts\gerar_dados.py
   ```
2. **Registar conector Debezium:**
   ```powershell
   Invoke-RestMethod -Uri "http://localhost:8083/connectors" -Method Post -ContentType "application/json" -InFile ".\debezium\connector.json"
   ```
3. **Executar job PyFlink:**
   ```powershell
   docker cp .\flink\g1_pipeline.py flink-jobmanager:/tmp/g1_pipeline.py
   docker exec -d flink-jobmanager flink run -py /tmp/g1_pipeline.py
```