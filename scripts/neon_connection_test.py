import os

import certifi
import psycopg
from psycopg.conninfo import conninfo_to_dict


def main():
    database_url = os.environ["DATABASE_URL"]
    params = conninfo_to_dict(database_url)

    # Validate database connection target.
    assert params["host"].endswith(".neon.tech")
    assert params["dbname"] == "agentguard_db"
    assert params["user"] == "agentguard_app"
    assert "-pooler" not in params["host"]

    # Secure SSL configuration.
    params["sslmode"] = "verify-full"
    params["sslrootcert"] = certifi.where()
    params["connect_timeout"] = 15
    params["gssencmode"] = "disable"

    print("Certificate path:", certifi.where())
    print("Connecting to Neon PostgreSQL...")

    with psycopg.connect(**params) as conn:
        # Verify client-side SSL.
        ssl_enabled = conn.pgconn.ssl_in_use

        print("Connection successful")
        print("Client SSL enabled:", ssl_enabled)
        print("SSL verification mode:", params["sslmode"])

        assert ssl_enabled, "Client SSL is not enabled"

        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    current_database(),
                    current_user,
                    current_setting('server_version'),
                    current_setting('TimeZone')
            """)

            database, role, version, timezone = cur.fetchone()

            print("Database:", database)
            print("Role:", role)
            print("PostgreSQL version:", version)
            print("Timezone:", timezone)

            assert database == "agentguard_db"
            assert role == "agentguard_app"
            assert timezone == "UTC"

            # Verify audit schema.
            cur.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM information_schema.schemata
                    WHERE schema_name = 'agentguard_audit'
                )
            """)

            schema_exists = cur.fetchone()[0]

            print("Audit schema exists:", schema_exists)

            assert schema_exists, "Audit schema is missing"

    print("-" * 50)
    print("NEON CONNECTION TEST: PASSED")
    print("-" * 50)


if __name__ == "__main__":
    main()
