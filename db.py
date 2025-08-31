def setup_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    # create if not exists (old tables won't change)
    cur.execute("""
      CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY,
        user_id BLOB,
        message BLOB,
        iv BLOB,
        tag BLOB,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    """)
    con.commit()

    # --- auto-migrate: add 'tag' if missing ---
    cur.execute("PRAGMA table_info(messages)")
    cols = [row[1] for row in cur.fetchall()]
    if "tag" not in cols:
        cur.execute("ALTER TABLE messages ADD COLUMN tag BLOB")
        con.commit()

    con.close()
