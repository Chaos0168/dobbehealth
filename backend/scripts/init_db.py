"""
init_db.py — bootstrap a fresh Postgres (e.g. a new Render database).

Runs schema.sql every boot (all statements are IF NOT EXISTS, so it is idempotent)
and runs seed.sql only when the users table is empty.

Usage: python scripts/init_db.py [path/to/database/dir]
"""
import asyncio
import os
import sys

import asyncpg


def _dsn() -> str:
    url = os.environ["DATABASE_URL"]
    url = url.replace("postgresql+asyncpg://", "postgresql://", 1)
    return url.replace("ssl=require", "sslmode=require")


async def main(sql_dir: str) -> None:
    conn = await asyncpg.connect(_dsn())
    try:
        with open(os.path.join(sql_dir, "schema.sql")) as f:
            await conn.execute(f.read())
        print("✅ Schema ensured")

        if await conn.fetchval("SELECT COUNT(*) FROM users") == 0:
            with open(os.path.join(sql_dir, "seed.sql")) as f:
                await conn.execute(f.read())
            print("🌱 Seed data inserted")
        else:
            print("ℹ️  Users already present, skipping seed")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "../database"))
