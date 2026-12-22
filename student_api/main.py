from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
import mysql.connector

app = FastAPI()

'''@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}'''

'''@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "API is running successfully"
    }'''

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="student_db"
    )

    return connection

@app.get("/db-check")
def check_database():
    try:
        connection = get_db_connection()

        if connection.is_connected():
            connection.close()

            return {
                "status": "success",
                "message": "MySQL connected successfully"
            }

    except mysql.connector.Error as error:
        return {
            "status": "error",
            "message": str(error)
        }

class Student (BaseModel):
    name: str
    email: str
    course:str

@app.post ("/students",status_code=201)
def create_student(student: Student):
    connection= get_db_connection()
    cursor =connection.cursor()

    query= "INSERT INTO students(name, email,course) VALUES (%s,%s,%s)"

    values= (
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query, values)
    connection.commit()

    student_id= cursor.lastrowid
    cursor.close()
    connection.close()

    return {
        "message":"Student created successfully",
        'student_id': student_id
        }


@app.get("/students")
def get_students():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query="select * FROM students"

    cursor.execute(query)

    students=cursor.fetchall()

    cursor.close()
    connection.close()

    return {"Student": students}


@app.get("/students/{student_id}")
def get_student(student_id:int):
    connection=get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query="select * from students where id = %s"
    cursor.execute(query,(student_id,))
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student == None:
        raise HTTPException(status_code=404,detail="student not found")
    return student



@app.put("/students/{student_id}")
def update_student(student_id:int, student:Student):

    connection=get_db_connection()
    cursor=connection.cursor()

    query=" update students set name =%s, email=%s, course=%s where id=%s"

    values =(student.name, student.email, student.course, student_id)
    cursor.execute(query,values)
    connection.commit()
    updated_rows=cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows ==0:
        raise HTTPException(status_code=404, detail="Student not found")
    return{"message": "Student updated successfully"}




@app.patch("/students/{student_id}")
def patch_student(student_id:int , student: StudentUpdate):
    connection=get_db_connection()
    cursor=connection.cursor()

    # Check whether the student exists
    cursor.execute("select * from students where id= %s", (student_id),)
    existing_student= cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(status_code=404, detail="student not found")

    # Update name if provided

    if student.name is not None:
        cursor.execute("update students set name = %s where id=%s",(student.name, student_id))

         # Update email if provided
    if student. email is not None:
        cursor.execute("update set email = %s where id = %s", student.email,student_id)

# Update course if provided
    if student .course is not None:
        cursor.excute("update students set course = %s where id = %s",(student.course,student_id))

    connection.commit()
    cursor .close()
    connection.close()

    return {"message": "student details updated successfully"}

@app.delete("/students/{student_id}")
def delete_student(student_id:int):
    connection= get_db_connection()
    cursor=connection.cursor()

    query="delete from students where id=%s"
    cursor.execute(query,(student_id,))
    connection.commit()
    deleted_rows=cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows ==0:
        raise HTTPException(status_code=404, detail="Student deleted successfully")
    return {"message": "Student deleted successfully"}


