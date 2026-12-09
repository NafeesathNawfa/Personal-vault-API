import csv
import io
import sqlite3
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

class Item(BaseModel):
    title:str
    status:str = "pending"
    category:str
    priority:int

con = sqlite3.connect("vault.db")
con.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        priority INTEGER NOT NULL DEFAULT 2
    )
""")

con.commit()
con.close()

def get_db():
    con = sqlite3.connect("vault.db")
    con.row_factory = sqlite3.Row
    return con

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Welcome to the vault.db"}

@app.get("/items/")
def read_items(category: str = None, status: str = None, priority: int = None, order_by: str = None, search: str = None):
    query ="SELECT * FROM items"
    conditions =[]
    params =[]

    if category is not None:
        conditions.append("category = ?")
        params.append(category)

    if status is not None:
        conditions.append("status =?")
        params.append(status)

    if priority is not None:
        conditions.append("priority= ?")
        params.append(priority)

    if search is not None:
        conditions.append("title LIKE ?")
        params.append(f"%{search}%")

    if conditions:
        query += " WHERE "+" AND ".join(conditions)

    if order_by is None or order_by.upper() == "ASC":
        query += " ORDER BY status DESC,priority ASC"
    elif order_by.upper() == "DESC":
        query += " ORDER BY status DESC,priority DESC"
    else:
        raise HTTPException(status_code=400, detail="Invalid order_by value. Use 'ASC' or 'DESC'.")

    con = get_db()
    try:
        c = con.execute(query, params)
        row = c.fetchall() 
        i =[dict(r) for r in row ]      
        return{"items": i}
    finally:
        con.close()

@app.get("/items/export")
def export_items():
    query = "SELECT * FROM items"
    con = get_db()
    try:
        c = con.execute(query)
        r = c.fetchall()

        dct =[dict(row) for row in r]
                
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames = ["id", "title","category","status","priority"])
        writer.writeheader()
        writer.writerows(dct)

        return Response(
            content = buffer.getvalue(),
            media_type= "text/csv",
            headers={"Content-Disposition": "attachment; filename=vault_data.csv"}
        )
    finally:
        con.close()

@app.get("/items/{item_id}")
def get_item(item_id:int):
    query = "SELECT * FROM items WHERE id = ?"
    con = get_db()
    try:
        c = con.execute(query, (item_id,))
        r = c.fetchone()

        if not r:
            raise HTTPException(status_code=404, detail= "Item not found")  
        return {"item": dict(r)}
    finally:
        con.close()

@app.post("/items/", status_code=201)
def create_item(item:Item):
    query ="INSERT INTO items(title, category, status, priority) values (?,?,?,?)"
    con = get_db()
    try:
        con.execute(query, (item.title, item.category, item.status, item.priority))
        con.commit()
        return {"message": "Item created successfully"}
    finally:
        con.close()

@app.put("/items/{item_id}")
def update_item(item_id: int, item:Item):
    query = "UPDATE items SET title = ?,category=?, status =?, priority =? WHERE id =?"
    con = get_db()
    try:
        c = con.execute(query, (item.title, item.category, item.status, item.priority, item_id))
        con.commit()
        if c.rowcount == 0:
            raise HTTPException(status_code=404, detail= "Item not found")
        return{"message": "Item updated successfully"}
    finally:
        con.close()

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    con = get_db()
    query ="DELETE FROM items where id = ?"
    try:
        c = con.execute(query, (item_id,))
        if c.rowcount == 0:
                raise HTTPException(status_code=404, detail= "Item not found")  
        con.commit()
        return {"message": "Deleted item successfully"}
    finally:
        con.close()