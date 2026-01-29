import sqlite3
import json

DB_FILE = "database_app.db"
class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_FILE, check_same_thread = False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

        self.create_tables()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS photos (
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                ID_document INTEGER,
                path TEXT,
                FOREIGN KEY(ID_Document) REFERENCES documents(ID) ON DELETE CASCADE
            )
        """)
        self.conn.commit()


    '''Документы'''
    def add_document(self, title):
        self.cursor.execute("""
            INSERT INTO documents (title)
            VALUES (?)""", (title,))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_documents(self):
        self.cursor.execute("""
            SELECT 
                documents.ID,
                documents.title,
                cover.path AS cover,
                COUNT(photos.ID) AS pages
            FROM documents

            LEFT JOIN photos cover ON cover.ID = (
                SELECT ID FROM photos 
                WHERE ID_document = documents.ID 
                ORDER BY ID ASC LIMIT 1
            )
            LEFT JOIN photos ON photos.ID_document = documents.ID
            GROUP BY documents.ID
            ORDER BY documents.ID DESC
        """)
        return self.cursor.fetchall()

    def get_document(self, id_document):
        self.cursor.execute("""
            SELECT 
                documents.ID,
                documents.title,
                COALESCE(
                    json_group_array(
                        json_object(
                            'ID', photos.ID,
                            'path', photos.path
                        )
                    ), '[]'
                ) AS photos
            FROM documents
            LEFT JOIN photos ON photos.ID_document = documents.ID
            WHERE documents.ID = ?
            GROUP BY documents.ID
        """, (id_document,))

        row = self.cursor.fetchone()
        if not row:
            return None

        result = {
            "ID": row["ID"],
            "title": row["title"],
            "photos": json.loads(row["photos"])
        }
        return result

    def update_document(self, id_document, title):
        self.cursor.execute("""
            UPDATE documents
            SET title = ?
            WHERE ID = ?
        """, (title, id_document))
        self.conn.commit()

    def delete_document(self, id_document):
        self.cursor.execute("""
            DELETE FROM documents
            WHERE ID = ?""", (id_document,))
        self.conn.commit()


    '''Изображения'''
    def add_image(self, id_document, path):
        self.cursor.execute("""
            INSERT INTO photos (ID_document, path)
            VALUES (?, ?)""", (id_document, path))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_images(self, id_document):
        self.cursor.execute("""
            SELECT *
            FROM photos
            WHERE ID_document = ?""", (id_document,))
        return self.cursor.fetchall()

    def delete_image(self, id_photo):
        self.cursor.execute("DELETE FROM photos WHERE ID = ?", (id_photo,))
        self.conn.commit()