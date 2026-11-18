"""Tiny synthetic read-only query boundary, not a general SQL security product."""
from pathlib import Path
import sqlite3

def prepare(path):
    with sqlite3.connect(path) as db:
        db.executescript("CREATE TABLE documents(member TEXT,label TEXT); INSERT INTO documents VALUES ('42','referral'),('42','attestation'),('99','private-other-member'); CREATE VIEW authorized_documents AS SELECT label FROM documents WHERE member='42';")

def execute(path,expression,parameters=()):
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
        def authorize(action,arg1,arg2,database,source):
            if action==sqlite3.SQLITE_SELECT:return sqlite3.SQLITE_OK
            if action==sqlite3.SQLITE_READ and (arg1=='authorized_documents' or arg1=='documents' and source=='authorized_documents'):return sqlite3.SQLITE_OK
            if action==sqlite3.SQLITE_FUNCTION and (arg2 or '').lower() in ('count','length'):return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        db.set_authorizer(authorize)
        budget=[0]
        def bounded():budget[0]+=1;return int(budget[0]>100)
        db.set_progress_handler(bounded,100)
        return db.execute(expression,parameters).fetchall()
