function calculateFine(dueDateStr, returnDateStr) {
    const FINE_PER_DAY = 5; 
    if (!dueDateStr) return 0;

    const due = new Date(dueDateStr);
    let end;

    if (returnDateStr) {
        end = new Date(returnDateStr);
    } else {
        end = new Date();
    }

    const diffMs = end - due;
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

    if (diffDays <= 0) return 0;
    return diffDays * FINE_PER_DAY;
}

function loadStats() {
    fetch('/api/admin/stats')
        .then(response => response.json())
        .then(stats => {
            if (stats.error) return;
            document.getElementById('stat-total-books').textContent = stats.total_books;
            document.getElementById('stat-active-borrowings').textContent = stats.active_borrowings;
            document.getElementById('stat-overdue-borrowings').textContent = stats.overdue_borrowings;
        })
        .catch(error => console.error('Error loading stats:', error));
}

function loadBooks() {
    fetch('/api/books')
        .then(response => response.json())
        .then(data => {
            const tbody = document.querySelector('#books-table tbody');
            const categoryFilter = document.getElementById('category-filter');
            const categories = new Set();

            tbody.innerHTML = '';
            data.forEach(book => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${book[0]}</td>
                    <td>${book[1]}</td>
                    <td>${book[2]}</td>
                    <td>${book[3]}</td>
                    <td>${book[4]}</td>
                    <td>${book[5]}</td>
                    <td>
                        <button onclick="editBook(${book[0]})">Edit</button>
                        <button onclick="deleteBook(${book[0]})">Delete</button>
                    </td>
                `;
                tbody.appendChild(row);

                if (book[4]) {
                    categories.add(book[4]);
                }
            });

            if (categoryFilter) {
                const current = categoryFilter.value;
                categoryFilter.innerHTML = '<option value="">All</option>';
                categories.forEach(cat => {
                    const option = document.createElement('option');
                    option.value = cat;
                    option.textContent = cat;
                    categoryFilter.appendChild(option);
                });
                if ([...categoryFilter.options].some(opt => opt.value === current)) {
                    categoryFilter.value = current;
                }
                applyCategoryFilter();
            }
        })
        .catch(error => console.error('Error loading books:', error));
}

function applyCategoryFilter() {
    const categoryFilter = document.getElementById('category-filter');
    if (!categoryFilter) return;
    const selected = categoryFilter.value.toLowerCase();
    const rows = document.querySelectorAll('#books-table tbody tr');

    rows.forEach(row => {
        const catText = row.children[4].textContent.toLowerCase();
        if (!selected || catText === selected) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

function loadBorrowings() {
    fetch('/api/borrowings')
        .then(response => response.json())
        .then(data => {
            const tbody = document.querySelector('#borrowings-table tbody');
            tbody.innerHTML = '';
            data.forEach(borrowing => {
                const bookId = borrowing[1];
                const bookName = borrowing[2];
                const category = borrowing[3];
                const studentId = borrowing[4];
                const issueDate = borrowing[5];
                const dueDate = borrowing[6];
                const returnDate = borrowing[7];
                const fine = calculateFine(dueDate, returnDate);

                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${bookId}</td>
                    <td>${bookName}</td>
                    <td>${category}</td>
                    <td>${studentId}</td>
                    <td>${issueDate}</td>
                    <td>${dueDate}</td>
                    <td>${returnDate || 'Not returned'}</td>
                    <td>${fine > 0 ? '₹' + fine : '-'}</td>
                `;
                tbody.appendChild(row);
            });
        })
        .catch(error => console.error('Error loading borrowings:', error));
}

document.addEventListener('DOMContentLoaded', function() {
    loadBooks();
    loadStats();

    const categoryFilter = document.getElementById('category-filter');
    if (categoryFilter) {
        categoryFilter.addEventListener('change', applyCategoryFilter);
    }

    const modal = document.getElementById('book-modal');
    const btn = document.getElementById('add-book-btn');
    const span = document.getElementsByClassName('close')[0];
    const form = document.getElementById('book-form');

    btn.onclick = function() {
        document.getElementById('modal-title').textContent = 'Add Book';
        form.reset();
        modal.style.display = 'block';
    }

    span.onclick = function() {
        modal.style.display = 'none';
    }

    window.onclick = function(event) {
        if (event.target == modal) {
            modal.style.display = 'none';
        }
    }

    form.onsubmit = function(e) {
        e.preventDefault();
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        const modalTitle = document.getElementById('modal-title').textContent;
        const isAdd = modalTitle === 'Add Book';
        const method = isAdd ? 'POST' : 'PUT';
        const url = isAdd ? '/api/books' : `/api/books/${data.book_id}`;

        fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        })
        .then(response => response.json())
        .then(result => {
            if (result.message) {
                alert(result.message);
                modal.style.display = 'none';
                loadBooks();
                loadStats();
            } else {
                alert(result.error || 'An error occurred');
            }
        })
        .catch(error => console.error('Error:', error));
    }
});

function showTab(tabName) {
    const tabs = document.querySelectorAll('.tab-content');
    const buttons = document.querySelectorAll('.tab-button');

    tabs.forEach(tab => tab.classList.remove('active'));
    buttons.forEach(button => button.classList.remove('active'));

    document.getElementById(tabName + '-tab').classList.add('active');
    event.target.classList.add('active');

    if (tabName === 'borrowings') {
        loadBorrowings();
    }
}

function editBook(id) {
    fetch(`/api/books/${id}`)
        .then(response => response.json())
        .then(book => {
            if (book.error) {
                alert(book.error);
                return;
            }
            document.getElementById('modal-title').textContent = 'Edit Book';
            document.getElementById('book-id').value = book[0];
            document.getElementById('book-name').value = book[1];
            document.getElementById('book-publisher').value = book[2];
            document.getElementById('borrow-fee').value = parseFloat(book[3]).toFixed(2);
            document.getElementById('book-category').value = book[4];
            document.getElementById('book-quantity').value = book[5];
            document.getElementById('book-modal').style.display = 'block';
        })
        .catch(error => console.error('Error loading book:', error));
}

function deleteBook(id) {
    if (confirm('Are you sure you want to delete this book?')) {
        fetch(`/api/books/${id}`, {
            method: 'DELETE',
        })
        .then(response => response.json())
        .then(result => {
            if (result.message) {
                alert(result.message);
                loadBooks();
            } else {
                alert(result.error || 'An error occurred');
            }
        })
        .catch(error => console.error('Error:', error));
    }
}
