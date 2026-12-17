import os
import random
from decimal import Decimal
import psycopg2
from faker import Faker

fake = Faker("pt_BR")

DB_HOST = os.getenv("PG_HOST", "127.0.0.1")
DB_PORT = os.getenv("PG_PORT", "5434")
DB_NAME = os.getenv("PG_DB", "postgres")
DB_USER = os.getenv("PG_USER", "admin")
DB_PASS = os.getenv("PG_PASS", "admin")

SEGMENTOS = ["Varejo", "Corporativo", "VIP", "E-commerce"]


def main(qtd_registros: int = 50):
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
    )
    conn.autocommit = True
    cur = conn.cursor()

    inseridos = 0
    while inseridos < qtd_registros:
        nome = fake.name()
        email = fake.unique.email()
        cidade = fake.city()
        estado = fake.estado_sigla()
        segmento = random.choice(SEGMENTOS)
        total_gasto = Decimal(f"{random.uniform(50.0, 5000.0):.2f}")

        cur.execute(
            """
            INSERT INTO public.clientes_lake (nome, email, cidade, estado, segmento, total_gasto)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (email) DO NOTHING;
            """,
            (nome, email, cidade, estado, segmento, total_gasto),
        )
        inseridos += cur.rowcount

    cur.execute("SELECT COUNT(*), SUM(total_gasto) FROM public.clientes_lake;")
    total, soma = cur.fetchone()
    print(f"Carga concluída: {total} clientes na base | Soma total_gasto = {soma}")

    cur.close()
    conn.close()


if __name__ == "__main__":
    main(50)
    