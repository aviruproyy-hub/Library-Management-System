from flask import Flask, request, jsonify, render_template, session, redirect, url_for
import models

app = Flask(__name__)
app.secret_key = '9520388f69392549aa200c0e18337523'

@app.route('/')
def index():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    password = request.form.get('password')
    if models.authenticate(password):
        session['logged_in'] = True
        return redirect(url_for('dashboard'))
    return render_template('index.html', error='Invalid password')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html')

@app.route('/api/books', methods=['GET'])
def get_books():
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    books = models.get_all_books()
    return jsonify(books)

@app.route('/api/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    book = models.get_book_by_id(book_id)
    if book:
        return jsonify(book)
    return jsonify({'error': 'Book not found'}), 404

@app.route('/api/books', methods=['POST'])
def add_book():
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    book_id = int(data.get('book_id'))
    name = data.get('name')
    publisher = data.get('publisher')
    borrowing_fee = float(data.get('borrow_fee'))
    category = data.get('category')
    quantity = int(data.get('quantity'))
    if models.add_book(book_id, name, publisher, borrowing_fee, category, quantity):
        return jsonify({'message': 'Book added successfully'}), 201
    return jsonify({'error': 'Failed to add book'}), 400

@app.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    name = data.get('name')
    publisher = data.get('publisher')
    borrowing_fee = float(data.get('borrow_fee'))
    category = data.get('category')
    quantity = int(data.get('quantity'))
    if models.update_book(book_id, name, publisher, borrowing_fee, category, quantity):
        return jsonify({'message': 'Book updated successfully'})
    return jsonify({'error': 'Failed to update book'}), 400

@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    if models.delete_book(book_id):
        return jsonify({'message': 'Book deleted successfully'})
    return jsonify({'error': 'Failed to delete book'}), 400

@app.route('/api/borrowings', methods=['GET'])
def get_borrowings():
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    borrowings = models.get_all_borrowings()
    return jsonify(borrowings)

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    if 'logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    stats = models.get_admin_stats()
    return jsonify(stats)

@app.route('/student')
def student_index():
    if 'student_id' in session:
        return redirect(url_for('student_dashboard'))
    return render_template('student_login.html')

@app.route('/student/signup', methods=['POST'])
def student_signup():
    email = request.form.get('email')
    password = request.form.get('password')
    if models.student_signup(email, password):
        return redirect(url_for('student_index'))
    return render_template('student_login.html', error='Signup failed')

@app.route('/student/login', methods=['POST'])
def student_login():
    email = request.form.get('email')
    password = request.form.get('password')
    student_id = models.student_login(email, password)
    if student_id:
        session['student_id'] = student_id
        return redirect(url_for('student_dashboard'))
    return render_template('student_login.html', error='Invalid credentials')

@app.route('/student/logout')
def student_logout():
    session.pop('student_id', None)
    return redirect(url_for('student_index'))

@app.route('/student/dashboard')
def student_dashboard():
    if 'student_id' not in session:
        return redirect(url_for('student_index'))
    return render_template('student_dashboard.html')

@app.route('/api/student/books', methods=['GET'])
def get_available_books():
    if 'student_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    student_id = session['student_id']
    books = models.get_available_books(student_id)
    return jsonify(books)

@app.route('/api/student/borrow/<int:book_id>', methods=['POST'])
def borrow_book(book_id):
    if 'student_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    student_id = session['student_id']
    if models.borrow_book(student_id, book_id):
        return jsonify({'message': 'Book borrowed successfully'})
    return jsonify({'error': 'Failed to borrow book'}), 400

@app.route('/api/student/return/<int:book_id>', methods=['POST'])
def return_book(book_id):
    if 'student_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    student_id = session['student_id']
    if models.return_book(student_id, book_id):
        return jsonify({'message': 'Book returned successfully'})
    return jsonify({'error': 'Failed to return book'}), 400

@app.route('/api/student/borrowings', methods=['GET'])
def get_student_borrowings():
    if 'student_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    student_id = session['student_id']
    borrowings = models.get_student_borrowings(student_id)
    return jsonify(borrowings)

@app.route('/api/student/search', methods=['GET'])
def search_books():
    if 'student_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    query = request.args.get('q', '')
    try:
        mydb = models.get_db_connection()
        mycursor = mydb.cursor()
        mycursor.execute("""
            SELECT b.* FROM books b
            LEFT JOIN (
                SELECT book_id, COUNT(*) as active_count FROM borrowings WHERE return_date IS NULL GROUP BY book_id
            ) br ON b.Bookid = br.book_id
            WHERE (b.Bookname LIKE %s OR b.category LIKE %s OR CAST(b.Bookid AS CHAR) LIKE %s) AND COALESCE(br.active_count, 0) < b.quantity
        """, (f'%{query}%', f'%{query}%', f'%{query}%'))
        books = mycursor.fetchall()
        mydb.close()
        return jsonify(books)
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'Search failed'}), 500

if __name__ == '__main__':
    app.run(debug=True)
