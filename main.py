# One API request plus database connection

from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

app = FastAPI()

load_dotenv()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

connection = psycopg2.connect(os.getenv('DATABASE_URL'))
# connection = psycopg2.connect(
#     host='localhost',
#     port='5432',
#     database='postgres',
#     user='postgres',
#     password='heer'
# )
class Student(BaseModel):
    id: int = None   
    name: str = None 
    course: str = None #here none is passes as default value for patch method as if one update it done than rest take default value 
# Get all students
@app.get("/students")
def get_all_students():
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()    
    result = []
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    cursor.close()
    return result     #[{"id":102,"name":"Elon","course":"React"},{"id":101,"name":"Steve Jobs","course":"AI"}]

@app.get('/students/{id}')
def get_single_student(id: int):
    try:
        cursor=connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s', (id,))
        row=cursor.fetchone()
        cursor.close()
        return{
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except: 
        raise HTTPException(status_code=404, detail = 'ID not found')

#create student record 
@app.post('/students')
def create_student_record(student: Student): #(student: dict):
    try:
        #here student will be this object of Student class 
        print(student.id, student.name, student.course) # this will not convert json into dictionary but server gave json and python know dictionary so explicitly do it 
        cursor=connection.cursor()
        cursor.execute('INSERT INTO students (id, name, course) VALUES (%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=201, detail="Student created")
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='Id Already exists')
#update student record 
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id=%s', (student.id, student.name, student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail="id does not exist" )
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail="Student updated successfully")
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail="Student with this ID already exists")

# partial update student record
@app.patch('/students/{id}')
def partial_update(id: int, student: Student):
    cursor = connection.cursor()
    if (student.id != None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s', (student.id, id))
    if (student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s', (student.name, id))
    if (student.course != None):
        cursor.execute('UPDATE students SET course=%s WHERE id=%s', (student.course, id))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404, detail='Invalid ID')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail='Record Partially Updated')

    
#Delete Student Record
@app.delete('/students/{id}')
def delete_student_record(id: int):
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM students WHERE id=%s", (id,))

        if cursor.rowcount == 0:
            cursor.close()
            raise HTTPException(status_code=404, detail="Invalid ID")

        connection.commit()
        cursor.close()
        return {"detail": "Record deleted successfully"}

    except psycopg2.Error:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=500, detail="Database error")