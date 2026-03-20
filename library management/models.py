import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="caramel",
        database="library"
    )

def authenticate(password):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT * FROM pass WHERE password=%s", (password,))
        result = mycursor.fetchone()
        mydb.close()
        return result is not None
    except Exception as e:
        print(f"Error: {e}")
        return False

def get_all_books():
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT * FROM books")
        books = mycursor.fetchall()
        mydb.close()
        return books
    except Exception as e:
        print(f"Error: {e}")
        return []

def get_book_by_id(book_id):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT * FROM books WHERE Bookid=%s", (book_id,))
        book = mycursor.fetchone()
        mydb.close()
        return book
    except Exception as e:
        print(f"Error: {e}")
        return None

def add_book(book_id, name, publisher, borrowing_fee, category, quantity):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT COUNT(*) FROM books WHERE Bookid = %s", (book_id,))
        if mycursor.fetchone()[0] > 0:
            mydb.close()
            return False
        mycursor.execute("INSERT INTO books (Bookid, Bookname, Publishername, borrowing_fee, category, quantity) VALUES (%s, %s, %s, %s, %s, %s)",
                         (book_id, name, publisher, borrowing_fee, category, quantity))
        mydb.commit()
        mydb.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def update_book(book_id, name, publisher, borrowing_fee, category, quantity):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("UPDATE books SET Bookname=%s, Publishername=%s, borrowing_fee=%s, category=%s, quantity=%s WHERE Bookid=%s",
                         (name, publisher, borrowing_fee, category, quantity, book_id))
        mydb.commit()
        mydb.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def delete_book(book_id):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT COUNT(*) FROM borrowings WHERE book_id=%s AND return_date IS NULL", (book_id,))
        active_borrowings = mycursor.fetchone()[0]
        if active_borrowings > 0:
            mydb.close()
            return False
        mycursor.execute("DELETE FROM borrowings WHERE book_id=%s", (book_id,))
        mycursor.execute("DELETE FROM books WHERE Bookid=%s", (book_id,))
        mydb.commit()
        mydb.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
def student_signup(email, password):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("INSERT INTO students (email, password) VALUES (%s, %s)", (email, password))
        mydb.commit()
        mydb.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def student_login(email, password):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT id FROM students WHERE email=%s AND password=%s", (email, password))
        result = mycursor.fetchone()
        mydb.close()
        return result[0] if result else None
    except Exception as e:
        print(f"Error: {e}")
        return None

def get_available_books(student_id):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("""
            SELECT b.* FROM books b
            LEFT JOIN (
                SELECT book_id, COUNT(*) as active_count FROM borrowings WHERE return_date IS NULL GROUP BY book_id
            ) br ON b.Bookid = br.book_id
            WHERE COALESCE(br.active_count, 0) < b.quantity
            AND b.Bookid NOT IN (
                SELECT book_id FROM borrowings WHERE student_id = %s AND return_date IS NULL
            )
        """, (student_id,))
        books = mycursor.fetchall()
        mydb.close()
        return books
    except Exception as e:
        print(f"Error: {e}")
        return []

def borrow_book(student_id, book_id):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("SELECT COUNT(*) FROM borrowings WHERE student_id=%s AND book_id=%s AND return_date IS NULL", (student_id, book_id))
        if mycursor.fetchone()[0] > 0:
            mydb.close()
            return False 
        mycursor.execute("SELECT COUNT(*) FROM borrowings WHERE book_id=%s AND return_date IS NULL", (book_id,))
        active_count = mycursor.fetchone()[0]
        if active_count >= 5:
            mydb.close()
            return False 
        from datetime import datetime, timedelta
        borrow_date = datetime.now().date()
        due_date = borrow_date + timedelta(days=14)
        mycursor.execute("INSERT INTO borrowings (student_id, book_id, borrow_date, due_date) VALUES (%s, %s, %s, %s)",
                         (student_id, book_id, borrow_date, due_date))
        mydb.commit()
        mydb.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def return_book(student_id, book_id):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        from datetime import date
        return_date = date.today()
        mycursor.execute("UPDATE borrowings SET return_date=%s WHERE student_id=%s AND book_id=%s AND return_date IS NULL",
                         (return_date, student_id, book_id))
        mydb.commit()
        mydb.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def get_student_borrowings(student_id):
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("""
            SELECT br.book_id, b.Bookname, b.Publishername, br.borrow_date, br.return_date, br.due_date
            FROM borrowings br
            JOIN books b ON br.book_id = b.Bookid
            WHERE br.student_id = %s
        """, (student_id,))
        borrowings = mycursor.fetchall()
        mydb.close()
        return borrowings
    except Exception as e:
        print(f"Error: {e}")
        return []

def get_all_borrowings():
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("""
            SELECT br.id, b.Bookid, b.Bookname, b.category, s.id as student_id, br.borrow_date, br.due_date, br.return_date
            FROM borrowings br
            JOIN books b ON br.book_id = b.Bookid
            JOIN students s ON br.student_id = s.id
            ORDER BY br.borrow_date DESC
        """)
        borrowings = mycursor.fetchall()
        mydb.close()
        return borrowings
    except Exception as e:
        print(f"Error: {e}")
        return []

def get_admin_stats():
    """
    Returns a dict with:
    - total_books
    - active_borrowings (return_date IS NULL)
    - overdue_borrowings (due_date < today AND return_date IS NULL)
    """
    try:
        mydb = get_db_connection()
        mycursor = mydb.cursor()

        mycursor.execute("SELECT COUNT(*) FROM books")
        total_books = mycursor.fetchone()[0]

        mycursor.execute("SELECT COUNT(*) FROM borrowings WHERE return_date IS NULL")
        active_borrowings = mycursor.fetchone()[0]

        mycursor.execute("""
            SELECT COUNT(*)
            FROM borrowings
            WHERE due_date < CURDATE() AND return_date IS NULL
        """)
        overdue_borrowings = mycursor.fetchone()[0]

        mydb.close()
        return {
            "total_books": total_books,
            "active_borrowings": active_borrowings,
            "overdue_borrowings": overdue_borrowings
        }
    except Exception as e:
        print(f"Error: {e}")
        return {
            "total_books": 0,
            "active_borrowings": 0,
            "overdue_borrowings": 0
        }
