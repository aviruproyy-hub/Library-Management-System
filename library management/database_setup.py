import mysql.connector

def setup_database():
    try:
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="caramel"
        )
        mycursor = mydb.cursor()

        mycursor.execute("CREATE DATABASE IF NOT EXISTS library")
        mycursor.execute("USE library")


        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                Bookid INT PRIMARY KEY,
                Bookname VARCHAR(255) NOT NULL,
                Publishername VARCHAR(255) NOT NULL,
                borrowing_fee DECIMAL(10,2) NOT NULL DEFAULT 49.00,
                category VARCHAR(255),
                quantity INT NOT NULL DEFAULT 1
            )
        """)

        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS pass (
                id INT AUTO_INCREMENT PRIMARY KEY,
                password VARCHAR(255) NOT NULL
            )
        """)

        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            )
        """)

        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS borrowings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                book_id INT NOT NULL,
                borrow_date DATE NOT NULL,
                due_date DATE NOT NULL,
                return_date DATE,
                FOREIGN KEY (student_id) REFERENCES students(id),
                FOREIGN KEY (book_id) REFERENCES books(Bookid)
            )
        """)

        mycursor.execute("SELECT COUNT(*) FROM pass")
        if mycursor.fetchone()[0] == 0:
            mycursor.execute("INSERT INTO pass (password) VALUES ('student')")

        mydb.commit()
        mydb.close()
        print("Database setup completed successfully.")
    except Exception as e:
        print(f"Error setting up database: {e}")

if __name__ == "__main__":
    setup_database()
