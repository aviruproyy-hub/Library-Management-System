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

document.addEventListener('DOMContentLoaded', function() {
    const availableBooksTable = document.getElementById('available-books-table').querySelector('tbody');
    const borrowedBooksTable = document.getElementById('borrowed-books-table').querySelector('tbody');

    loadAvailableBooks();
    loadBorrowedBooks();

    const searchInput = document.getElementById('search-input');
    searchInput.addEventListener('input', function() {
        loadAvailableBooks(searchInput.value);
    });

    window.showTab = function(tab) {
        document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
        document.querySelectorAll('.tab-button').forEach(btn => btn.classList.remove('active'));
        document.getElementById(tab + '-tab').classList.add('active');
        event.target.classList.add('active');
    };

    function loadAvailableBooks(query = '') {
        const url = query ? `/api/student/search?q=${encodeURIComponent(query)}` : '/api/student/books';
        fetch(url)
            .then(response => response.json())
            .then(books => {
                availableBooksTable.innerHTML = '';
                books.forEach(book => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${book[0]}</td>
                        <td>${book[1]}</td>
                        <td>${book[2]}</td>
                        <td>${book[4] || 'N/A'}</td>
                        <td>${parseFloat(book[3]).toFixed(2)}</td>
                        <td><button onclick="borrowBook(${book[0]})">Borrow</button></td>
                    `;
                    availableBooksTable.appendChild(row);
                });
            });
    }

    function loadBorrowedBooks() {
        fetch('/api/student/borrowings')
            .then(response => response.json())
            .then(borrowings => {
                borrowedBooksTable.innerHTML = '';
                borrowings.forEach(borrowing => {
                    const name = borrowing[1];
                    const publisher = borrowing[2];
                    const borrowDate = borrowing[3];
                    const returnDate = borrowing[4];
                    const dueDate = borrowing[5];
                    const fine = calculateFine(dueDate, returnDate);

                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${name}</td>
                        <td>${publisher}</td>
                        <td>${borrowDate}</td>
                        <td>${dueDate}</td>
                        <td>${returnDate || 'Not returned'}</td>
                        <td>${fine > 0 ? '₹' + fine : '-'}</td>
                        <td>${returnDate ? '' : '<button onclick="returnBook(' + borrowing[0] + ')">Return</button>'}</td>
                    `;
                    borrowedBooksTable.appendChild(row);
                });
            });
    }

    window.borrowBook = function(bookId) {
        fetch(`/api/student/borrow/${bookId}`, {
            method: 'POST',
        })
        .then(response => response.json())
        .then(result => {
            if (result.message) {
                alert(result.message);
                loadAvailableBooks();
                loadBorrowedBooks();
            } else {
                alert(result.error);
            }
        });
    };

    window.returnBook = function(borrowingId) {
        fetch(`/api/student/return/${borrowingId}`, {
            method: 'POST',
        })
        .then(response => response.json())
        .then(result => {
            if (result.message) {
                alert(result.message);
                loadAvailableBooks();
                loadBorrowedBooks();
            } else {
                alert(result.error);
            }
        });
    };
});
