from __future__ import annotations
import sqlite3
from pathlib import Path

class Database:
    def __init__(self, path: Path | None = None):
        self.path = path or Path.home()/'.local/share/bookminal/bookminal.sqlite3'
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS books(id INTEGER PRIMARY KEY,path TEXT UNIQUE NOT NULL,title TEXT NOT NULL,author TEXT NOT NULL,last_opened TEXT,progress REAL DEFAULT 0,chapter INTEGER DEFAULT 0,page INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS bookmarks(id INTEGER PRIMARY KEY,book_id INTEGER NOT NULL,chapter INTEGER NOT NULL,page INTEGER NOT NULL,note TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY,book_id INTEGER NOT NULL,chapter INTEGER NOT NULL,page INTEGER NOT NULL,seconds INTEGER DEFAULT 0,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            ''')
            columns = {row[1] for row in db.execute('PRAGMA table_info(books)')}
            if 'chapter' not in columns: db.execute('ALTER TABLE books ADD COLUMN chapter INTEGER DEFAULT 0')
            if 'page' not in columns: db.execute('ALTER TABLE books ADD COLUMN page INTEGER DEFAULT 0')
    def connect(self): return sqlite3.connect(self.path)
    def add_book(self,path,title,author):
        with self.connect() as db:
            row=db.execute('SELECT id FROM books WHERE path=?',(path,)).fetchone()
            if row: return row[0]
            return db.execute('INSERT INTO books(path,title,author) VALUES(?,?,?)',(path,title,author)).lastrowid
    def get_book(self,book_id):
        with self.connect() as db: return db.execute('SELECT * FROM books WHERE id=?',(book_id,)).fetchone()
    def find_book(self,path):
        with self.connect() as db: return db.execute('SELECT * FROM books WHERE path=?',(path,)).fetchone()
    def books(self,sort='recent',keyword=''):
        order={'title':'title COLLATE NOCASE','author':'author COLLATE NOCASE','recent':"COALESCE(last_opened,'') DESC,title COLLATE NOCASE"}.get(sort,'title COLLATE NOCASE')
        with self.connect() as db: return db.execute(f'SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY {order}',(f'%{keyword}%',f'%{keyword}%')).fetchall()
    def update_position(self,book_id,chapter,page,total):
        with self.connect() as db: db.execute("UPDATE books SET chapter=?,page=?,progress=?,last_opened=datetime('now') WHERE id=?",(chapter,page,min(((chapter+1)/(max(total,1))),1),book_id))
    def add_bookmark(self,book_id,chapter,page,note=''):
        with self.connect() as db: db.execute('INSERT INTO bookmarks(book_id,chapter,page,note) VALUES(?,?,?,?)',(book_id,chapter,page,note))
    def bookmarks(self,book_id=None):
        with self.connect() as db: return db.execute('SELECT * FROM bookmarks'+(' WHERE book_id=?' if book_id else '')+' ORDER BY created_at DESC',((book_id,) if book_id else ())).fetchall()
    def add_history(self,book_id,chapter,page,seconds=0):
        with self.connect() as db: db.execute('INSERT INTO history(book_id,chapter,page,seconds) VALUES(?,?,?,?)',(book_id,chapter,page,seconds))
    def setting(self,key,default=''):
        with self.connect() as db:
            row=db.execute('SELECT value FROM settings WHERE key=?',(key,)).fetchone(); return row[0] if row else default
    def set_setting(self,key,value):
        with self.connect() as db: db.execute('INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)',(key,str(value)))
    def stats(self):
        with self.connect() as db: return {'books':db.execute('SELECT COUNT(*) FROM books').fetchone()[0],'bookmarks':db.execute('SELECT COUNT(*) FROM bookmarks').fetchone()[0],'seconds':db.execute('SELECT COALESCE(SUM(seconds),0) FROM history').fetchone()[0]}
