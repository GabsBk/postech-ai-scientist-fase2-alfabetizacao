# Databricks notebook source
#DEFINIÇÃO DE CATÁLOGO, SCHEMAS, TABELAS DE MONITORAÇÃO E CONFIGURAÇÕES INICIAIS

#CATALOGOS E SCHEMAS-----------------------------------------------------------------------------
##Criação do catálogo
CATALOG_NAME = "inep_alfabetizacao"

##Dicionário de schemas
SCHEMA_COMMENTS = {
                    "bronze": "Camada Bronze: Dados brutos ingeridos da Base dos Dados (INEP).",
                    "silver": "Camada Silver: Dados limpos, tipados, com dicionario aplicado e regras de qualidade.",
                    "gold": "Camada Gold: Datasets consolidados para BI e modelagem de IA.",
                    "qa": "Quality Assurance: Logs de execucao, metricas de joins e observabilidade."}

##Cria o catálogo principal
spark.sql(f"CREATE CATALOG IF NOT EXISTS {CATALOG_NAME}")

##Cria cada schema com comentários
for schema_name, comment in SCHEMA_COMMENTS.items():
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG_NAME}.{schema_name} COMMENT '{comment}'")


#VOLUMES-----------------------------------------------------------------------------------------
##Criação de volumes para os dados
VOLUMES = [(f"{CATALOG_NAME}.bronze.landing_zone", "Volume para arquivos brutos de carga batch"),
           (f"{CATALOG_NAME}.bronze.streaming_in", "Volume para simulacao de eventos em tempo real"),
           (f"{CATALOG_NAME}.qa.mon_logs", "Volume para logs de execucao, observabilidade e FinOps")]

##Atribuição de caminho e relacionamento de descrição com os volumes
for volume_path, comment in VOLUMES: 
    spark.sql(f"CREATE VOLUME IF NOT EXISTS {volume_path} COMMENT '{comment}'")


#VARIÁVEIS REFERENCIA-----------------------------------------------------------------------------
##Variáveis de caminho para referências em outros notebooks
SCHEMA_BRONZE = f"{CATALOG_NAME}.bronze"
SCHEMA_SILVER = f"{CATALOG_NAME}.silver"
SCHEMA_GOLD = f"{CATALOG_NAME}.gold"
SCHEMA_QA = f"{CATALOG_NAME}.qa"

PATH_LANDING_ZONE = f"/Volumes/{CATALOG_NAME}/bronze/landing_zone"
PATH_STREAMING_IN = f"/Volumes/{CATALOG_NAME}/bronze/streaming_in"
PATH_MON_LOGS = f"/Volumes/{CATALOG_NAME}/qa/mon_logs"


#TABELAS DE GOVERNANÇA E OBSERVABILIDADE (QA)---------------------------------------------------
##Criação de tabela de logs de execução de pipelines
spark.sql(f"""
CREATE TABLE IF NOT EXISTS {SCHEMA_QA}.pipeline_execution_logs (
    exec_id STRING        COMMENT 'ID único da execução (UUID)',
    pipeline_name STRING  COMMENT 'Nome do notebook/pipeline executado',
    layer STRING          COMMENT 'Camada de dados processada: BRONZE, SILVER ou GOLD',
    start_time TIMESTAMP  COMMENT 'Data e hora de inicio da execução',
    end_time TIMESTAMP    COMMENT 'Data e hora de finalizacao da execução',
    duration DOUBLE       COMMENT 'Tempo de execução em segundos',
    status STRING         COMMENT 'Status da execução: SUCCESS, FAILED ou WARNING',
    error_msg STRING      COMMENT 'Mensagem de erro, em caso de falha',
    n_records BIGINT      COMMENT 'Quantidade de registros processados',
    n_bytes BIGINT        COMMENT 'Tamanho em bytes dos arquivos processados'
  )
USING DELTA
COMMENT 'Auditoria de tempo de execução, volume processado (registros e bytes) e falhas em rotinas batch/streaming';
""")

##Criação de tabela de auditoria da qualidade dos dados
spark.sql(f"""
CREATE TABLE IF NOT EXISTS {SCHEMA_QA}.data_quality_audit (
    audit_id STRING         COMMENT 'ID único do teste de qualidade (UUID)',
    target_table STRING     COMMENT 'Nome da tabela alvo auditada',
    checked_rule STRING     COMMENT 'Nome da regra de qualidade testada',
    ok_records BIGINT       COMMENT 'Quantidade de registros que passaram no teste',
    notok_records BIGINT    COMMENT 'Quantidade de registros que falharam no teste',
    compliance_rate DOUBLE  COMMENT 'Percentual de conformidade (0 a 100%)',
    details STRING          COMMENT 'Detalhes do teste',
    audit_time TIMESTAMP    COMMENT 'Data e hora da execução do teste'
    )
USING DELTA
COMMENT 'Registros de conformidade de regras de negócio e qualidade de dados';
""")

##Criação de tabela de métrica de match de joins (para camadas Silver e Gold)
spark.sql(f"""
CREATE TABLE IF NOT EXISTS {SCHEMA_QA}.join_match_metrics (
    metric_id STRING        COMMENT 'ID único da medição do join (UUID)',
    source_table STRING     COMMENT 'Tabela fato ou origem do join',
    target_table STRING     COMMENT 'Tabela de dimensão ou destino do join',
    join_columns STRING     COMMENT 'Colunas utilizadas no join',
    source_records BIGINT   COMMENT 'Quantidade de registros na tabela origem/fato',
    matched_records BIGINT  COMMENT 'Quantidade de registros que encontraram correspondência',
    match_rate DOUBLE      COMMENT 'Percentual de registros que encontraram correspondência (0 a 100%)',
    metric_time TIMESTAMP   COMMENT 'Data e hora da execução do teste'
    )
USING DELTA
COMMENT 'Monitoramento de integridade de dados em joins entre tabelas (para camadas Silver e Gold)';
""")


#CHECAGENS---------------------------------------------------------------------------------------
print("-" * 80)
print(f"RELATÓRIO DE SETUP - CATÁLOGO:'{CATALOG_NAME}'")
print("-" * 80)

print("\n 1. SCHEMAS CRIADOS:")
for schema_name, comment in SCHEMA_COMMENTS.items():
    print(f" ✅ {CATALOG_NAME}.{schema_name} ➔ {comment}")

print("\n 2. VOLUMES REGISTRADOS NO UNITY CATALOG:") 
for volume_path, comment in VOLUMES: 
    print(f" ✅ {volume_path} ➔ {comment}") 

print("\n 3. TABELAS DE GOVERNANÇA E OBSERVABILIDADE(QA) CRIADAS:")
qa_tables_df = spark.sql (f"SHOW TABLES IN {SCHEMA_QA}")
for row in qa_tables_df.collect(): print(f" ✅ {SCHEMA_QA}.{row['tableName']}")

print("\n 4. VARIÁVEIS DE REFERÊNCIA:")
print(f" ✅ SCHEMA_BRONZE = '{SCHEMA_BRONZE}'")
print(f" ✅ SCHEMA_SILVER = '{SCHEMA_SILVER}'")
print(f" ✅ SCHEMA_GOLD = '{SCHEMA_GOLD}'")
print(f" ✅ SCHEMA_QA = '{SCHEMA_QA}'")
print(f" ✅ PATH_LANDING_ZONE = '{PATH_LANDING_ZONE}'")
print(f" ✅ PATH_STREAMING_IN = '{PATH_STREAMING_IN}'")
print(f" ✅ PATH_MON_LOGS = '{PATH_MON_LOGS}'")

#Exibe a relação oficial dos schemas registrados no catálogo principal
display(spark.sql(f"SHOW SCHEMAS IN {CATALOG_NAME}"))
display(spark.sql(f"SHOW TABLES IN {SCHEMA_QA}"))