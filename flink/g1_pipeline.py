import os
from pyflink.table import EnvironmentSettings, TableEnvironment

def main():
    env_settings = EnvironmentSettings.in_streaming_mode()
    t_env = TableEnvironment.create(env_settings)

    # Configuração de checkpointing para garantir escrita consistente no S3/Alarik
    config = t_env.get_config().get_configuration()
    config.set_string("execution.checkpointing.interval", "10s")
    config.set_string("execution.checkpointing.mode", "EXACTLY_ONCE")

    # Configuração do endpoint S3 (Alarik)
    alarik_endpoint = os.getenv("S3_ENDPOINT", "http://alarik:8080")
    access_key = os.getenv("AWS_ACCESS_KEY_ID", "SUA_ACCESS_KEY")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "SUA_SECRET_KEY")

    config.set_string("s3.endpoint", alarik_endpoint)
    config.set_string("s3.path.style.access", "true")
    config.set_string("s3.access-key", access_key)
    config.set_string("s3.secret-key", secret_key)

    # Tabela de origem: tópico Kafka alimentado pelo Debezium
    t_env.execute_sql("""
        CREATE TABLE clientes_cdc_source (
            payload STRING
        ) WITH (
            'connector' = 'kafka',
            'topic' = 'cdc.public.clientes_lake',
            'properties.bootstrap.servers' = 'kafka:9092',
            'properties.group.id' = 'flink-bronze-clientes',
            'scan.startup.mode' = 'earliest-offset',
            'format' = 'raw'
        )
    """)

    # Tabela de destino: Camada Bronze no Alarik (S3)
    t_env.execute_sql("""
        CREATE TABLE clientes_bronze_sink (
            payload STRING
        ) WITH (
            'connector' = 'filesystem',
            'path' = 's3a://datalake/bronze/clientes_lake/',
            'format' = 'raw',
            'sink.rolling-policy.file-size' = '1MB',
            'sink.rolling-policy.rollover-interval' = '30s',
            'sink.rolling-policy.check-interval' = '10s'
        )
    """)

    # Inicia o streaming contínuo da origem para o Data Lake
    print("A iniciar pipeline PyFlink: Kafka -> Alarik (Bronze)...")
    t_env.execute_sql("""
        INSERT INTO clientes_bronze_sink
        SELECT payload FROM clientes_cdc_source
    """).wait()

if __name__ == "__main__":
    main()
    