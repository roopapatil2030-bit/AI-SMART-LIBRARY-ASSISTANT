import streamlit as st
import sqlite3
from datetime import date, timedelta
import random

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Smart Library Assistant",
    page_icon="📚",
    layout="wide"
)

DB = "library.db"


# =========================================================
# DATABASE
# =========================================================

def connection():
    return sqlite3.connect(DB)


def create_database():

    conn = connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            isbn TEXT UNIQUE,
            publisher TEXT,
            quantity INTEGER DEFAULT 1,
            available INTEGER DEFAULT 1
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            usn TEXT UNIQUE,
            email TEXT,
            phone TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS issued_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            book_id INTEGER,
            issue_date TEXT,
            due_date TEXT,
            return_date TEXT,
            status TEXT
        )
    """)

    # Sample books
    cur.execute("SELECT COUNT(*) FROM books")
    if cur.fetchone()[0] == 0:

        books = [
            (
                "Python Crash Course",
                "Eric Matthes",
                "Programming",
                "9781593279288",
                "No Starch Press",
                5,
                5
            ),
            (
                "Artificial Intelligence",
                "Stuart Russell",
                "AI",
                "9780134610993",
                "Pearson",
                4,
                4
            ),
            (
                "Clean Code",
                "Robert C. Martin",
                "Software Engineering",
                "9780132350884",
                "Prentice Hall",
                5,
                5
            ),
            (
                "Introduction to Algorithms",
                "Cormen",
                "Computer Science",
                "9780262033848",
                "MIT Press",
                3,
                3
            ),
            (
                "Deep Learning",
                "Ian Goodfellow",
                "Data Science",
                "9780262035613",
                "MIT Press",
                4,
                4
            )
        ]

        cur.executemany("""
            INSERT INTO books
            (title, author, category, isbn, publisher, quantity, available)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, books)

    # Sample students
    cur.execute("SELECT COUNT(*) FROM students")

    if cur.fetchone()[0] == 0:

        students = [
            (
                "Ankita Patil",
                "BCA001",
                "ankita@gmail.com",
                "9876543210"
            ),
            (
                "Rahul Kumar",
                "BCA002",
                "rahul@gmail.com",
                "9876543211"
            ),
            (
                "Priya Sharma",
                "BCA003",
                "priya@gmail.com",
                "9876543212"
            )
        ]

        cur.executemany("""
            INSERT INTO students
            (name, usn, email, phone)
            VALUES (?, ?, ?, ?)
        """, students)

    conn.commit()
    conn.close()


create_database()


# =========================================================
# DATABASE FUNCTIONS
# =========================================================

def get_books():

    conn = connection()

    data = conn.execute("""
        SELECT * FROM books
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return data


def get_students():

    conn = connection()

    data = conn.execute("""
        SELECT * FROM students
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return data


def search_books(keyword):

    conn = connection()

    key = f"%{keyword}%"

    data = conn.execute("""
        SELECT * FROM books
        WHERE title LIKE ?
        OR author LIKE ?
        OR category LIKE ?
        OR isbn LIKE ?
    """, (key, key, key, key)).fetchall()

    conn.close()

    return data


def get_issued_books():

    conn = connection()

    data = conn.execute("""
        SELECT
            issued_books.id,
            students.name,
            students.usn,
            books.title,
            issued_books.issue_date,
            issued_books.due_date,
            issued_books.return_date,
            issued_books.status
        FROM issued_books
        JOIN students
        ON issued_books.student_id = students.id
        JOIN books
        ON issued_books.book_id = books.id
        ORDER BY issued_books.id DESC
    """).fetchall()

    conn.close()

    return data


def statistics():

    conn = connection()

    total_books = conn.execute(
        "SELECT COALESCE(SUM(quantity),0) FROM books"
    ).fetchone()[0]

    available = conn.execute(
        "SELECT COALESCE(SUM(available),0) FROM books"
    ).fetchone()[0]

    students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    issued = conn.execute("""
        SELECT COUNT(*)
        FROM issued_books
        WHERE status = 'Issued'
    """).fetchone()[0]

    titles = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    conn.close()

    return titles, total_books, available, students, issued


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("📚 AI Smart Library")

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📚 Books",
        "➕ Add Book",
        "👨‍🎓 Students",
        "➕ Add Student",
        "🔍 Search",
        "📖 Issue Book",
        "↩️ Return Book",
        "📋 Issue History",
        "📊 Dashboard",
        "🤖 AI Chat",
        "📝 AI Summary",
        "⭐ Recommendations",
        "❓ Quiz Generator",
        "📄 PDF Chat",
        "👤 Login"
    ]
)


# =========================================================
# HOME
# =========================================================

if menu == "🏠 Home":

    st.title("📚 AI Smart Library Assistant")

    st.subheader(
        "Your Intelligent Digital Library"
    )

    titles, total, available, students, issued = statistics()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("📚 Book Titles", titles)
    c2.metric("📖 Total Copies", total)
    c3.metric("📗 Available", available)
    c4.metric("📕 Issued", issued)

    st.divider()

    st.subheader("✨ Features")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.write("📚 Book Management")
        st.write("🔍 Smart Search")
        st.write("📖 Issue & Return")
        st.write("👨‍🎓 Student Management")
        st.write("📋 Issue History")

    with col2:

        st.write("🤖 AI Chatbot")
        st.write("📝 AI Summary")
        st.write("⭐ AI Recommendations")
        st.write("❓ AI Quiz Generator")
        st.write("📄 PDF Chat")

    with col3:

        st.write("📊 Dashboard")
        st.write("📈 Library Statistics")
        st.write("🔐 Login System")
        st.write("🗃️ SQLite Database")
        st.write("📱 Streamlit Interface")


# =========================================================
# BOOKS
# =========================================================

elif menu == "📚 Books":

    st.title("📚 Library Books")

    books = get_books()

    if not books:

        st.info("No books available.")

    else:

        for book in books:

            with st.expander(
                f"📖 {book[1]} — {book[2]}"
            ):

                c1, c2 = st.columns(2)

                with c1:

                    st.write(
                        f"**Category:** {book[3]}"
                    )

                    st.write(
                        f"**ISBN:** {book[4]}"
                    )

                    st.write(
                        f"**Publisher:** {book[5]}"
                    )

                with c2:

                    st.write(
                        f"**Total:** {book[6]}"
                    )

                    st.write(
                        f"**Available:** {book[7]}"
                    )

                    if book[7] > 0:
                        st.success("Available")
                    else:
                        st.error("Not Available")


# =========================================================
# ADD BOOK
# =========================================================

elif menu == "➕ Add Book":

    st.title("➕ Add New Book")

    title = st.text_input("Book Title")
    author = st.text_input("Author")

    category = st.selectbox(
        "Category",
        [
            "Programming",
            "Artificial Intelligence",
            "Data Science",
            "Computer Science",
            "Database",
            "Cyber Security",
            "Software Engineering",
            "Mathematics",
            "Other"
        ]
    )

    isbn = st.text_input("ISBN")
    publisher = st.text_input("Publisher")

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        value=1
    )

    if st.button("➕ Add Book"):

        if title.strip() == "" or author.strip() == "":

            st.error(
                "Book title and author are required."
            )

        else:

            try:

                conn = connection()

                conn.execute("""
                    INSERT INTO books
                    (title, author, category, isbn,
                     publisher, quantity, available)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    title,
                    author,
                    category,
                    isbn,
                    publisher,
                    quantity,
                    quantity
                ))

                conn.commit()
                conn.close()

                st.success(
                    "✅ Book added successfully!"
                )

            except sqlite3.IntegrityError:

                st.error(
                    "ISBN already exists."
                )


# =========================================================
# STUDENTS
# =========================================================

elif menu == "👨‍🎓 Students":

    st.title("👨‍🎓 Students")

    students = get_students()

    for student in students:

        st.write(
            f"**{student[1]}** | "
            f"USN: {student[2]} | "
            f"Email: {student[3]} | "
            f"Phone: {student[4]}"
        )

        st.divider()


# =========================================================
# ADD STUDENT
# =========================================================

elif menu == "➕ Add Student":

    st.title("➕ Add Student")

    name = st.text_input("Student Name")
    usn = st.text_input("USN")
    email = st.text_input("Email")
    phone = st.text_input("Phone")

    if st.button("➕ Add Student"):

        if not name or not usn:

            st.error(
                "Name and USN are required."
            )

        else:

            try:

                conn = connection()

                conn.execute("""
                    INSERT INTO students
                    (name, usn, email, phone)
                    VALUES (?, ?, ?, ?)
                """, (
                    name,
                    usn,
                    email,
                    phone
                ))

                conn.commit()
                conn.close()

                st.success(
                    "✅ Student added successfully!"
                )

            except sqlite3.IntegrityError:

                st.error(
                    "USN already exists."
                )


# =========================================================
# SEARCH
# =========================================================

elif menu == "🔍 Search":

    st.title("🔍 Smart Book Search")

    keyword = st.text_input(
        "Search by title, author, category or ISBN"
    )

    if keyword:

        results = search_books(keyword)

        if results:

            st.success(
                f"{len(results)} result(s) found."
            )

            for book in results:

                st.subheader(
                    f"📖 {book[1]}"
                )

                st.write(
                    f"Author: {book[2]}"
                )

                st.write(
                    f"Category: {book[3]}"
                )

                st.write(
                    f"Available: {book[7]}"
                )

                st.divider()

        else:

            st.warning(
                "No books found."
            )


# =========================================================
# ISSUE BOOK
# =========================================================

elif menu == "📖 Issue Book":

    st.title("📖 Issue Book")

    students = get_students()

    books = [
        book for book in get_books()
        if book[7] > 0
    ]

    if not students:

        st.warning("No students found.")

    elif not books:

        st.warning("No books available.")

    else:

        student_map = {
            f"{s[1]} - {s[2]}": s[0]
            for s in students
        }

        book_map = {
            f"{b[1]} - Available: {b[7]}": b[0]
            for b in books
        }

        student = st.selectbox(
            "Select Student",
            list(student_map.keys())
        )

        book = st.selectbox(
            "Select Book",
            list(book_map.keys())
        )

        issue_date = st.date_input(
            "Issue Date",
            date.today()
        )

        due_date = st.date_input(
            "Due Date",
            date.today() + timedelta(days=14)
        )

        if st.button("📖 Issue Book"):

            if due_date < issue_date:

                st.error(
                    "Due date cannot be before issue date."
                )

            else:

                conn = connection()

                book_id = book_map[book]
                student_id = student_map[student]

                conn.execute("""
                    INSERT INTO issued_books
                    (student_id, book_id,
                     issue_date, due_date, status)
                    VALUES (?, ?, ?, ?, 'Issued')
                """, (
                    student_id,
                    book_id,
                    str(issue_date),
                    str(due_date)
                ))

                conn.execute("""
                    UPDATE books
                    SET available = available - 1
                    WHERE id = ?
                """, (book_id,))

                conn.commit()
                conn.close()

                st.success(
                    "✅ Book issued successfully!"
                )


# =========================================================
# RETURN BOOK
# =========================================================

elif menu == "↩️ Return Book":

    st.title("↩️ Return Book")

    issued = [
        x for x in get_issued_books()
        if x[7] == "Issued"
    ]

    if not issued:

        st.info(
            "No books are currently issued."
        )

    else:

        issue_map = {
            f"{x[1]} - {x[3]}": x[0]
            for x in issued
        }

        selected = st.selectbox(
            "Select Book",
            list(issue_map.keys())
        )

        if st.button("↩️ Return Book"):

            issue_id = issue_map[selected]

            conn = connection()

            row = conn.execute("""
                SELECT book_id
                FROM issued_books
                WHERE id = ?
            """, (issue_id,)).fetchone()

            if row:

                book_id = row[0]

                conn.execute("""
                    UPDATE issued_books
                    SET return_date = ?,
                        status = 'Returned'
                    WHERE id = ?
                """, (
                    str(date.today()),
                    issue_id
                ))

                conn.execute("""
                    UPDATE books
                    SET available = available + 1
                    WHERE id = ?
                """, (book_id,))

                conn.commit()

                st.success(
                    "✅ Book returned successfully!"
                )

            conn.close()


# =========================================================
# ISSUE HISTORY
# =========================================================

elif menu == "📋 Issue History":

    st.title("📋 Issue History")

    data = get_issued_books()

    if data:

        for item in data:

            st.write(
                f"👤 **{item[1]}** | "
                f"📖 **{item[3]}** | "
                f"Issue: {item[4]} | "
                f"Due: {item[5]} | "
                f"Status: {item[7]}"
            )

            st.divider()

    else:

        st.info("No issue history.")


# =========================================================
# DASHBOARD
# =========================================================

elif menu == "📊 Dashboard":

    st.title("📊 Library Dashboard")

    titles, total, available, students, issued = statistics()

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("📚 Titles", titles)
    c2.metric("📖 Copies", total)
    c3.metric("📗 Available", available)
    c4.metric("👨‍🎓 Students", students)
    c5.metric("📕 Issued", issued)

    st.divider()

    st.subheader("📈 Book Status")

    st.bar_chart({
        "Available": available,
        "Issued": total - available
    })

    st.subheader("📚 Books by Category")

    conn = connection()

    categories = conn.execute("""
        SELECT category, SUM(quantity)
        FROM books
        GROUP BY category
    """).fetchall()

    conn.close()

    if categories:

        category_data = {
            category: quantity
            for category, quantity in categories
        }

        st.bar_chart(category_data)


# =========================================================
# AI CHAT
# =========================================================

elif menu == "🤖 AI Chat":

    st.title("🤖 AI Library Chatbot")

    question = st.text_area(
        "Ask your question",
        placeholder=(
            "Example: Explain Artificial Intelligence "
            "in simple words."
        )
    )

    if st.button("🤖 Generate Answer"):

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

        else:

            # Simple built-in AI-style responses
            q = question.lower()

            if "python" in q:

                answer = (
                    "Python is a popular programming language "
                    "used for web development, automation, "
                    "data science and Artificial Intelligence."
                )

            elif "artificial intelligence" in q or "ai" in q:

                answer = (
                    "Artificial Intelligence is a technology "
                    "that allows computers to perform tasks "
                    "that normally require human intelligence."
                )

            elif "database" in q:

                answer = (
                    "A database is an organized collection of "
                    "data that can be stored, searched and managed."
                )

            elif "library" in q:

                answer = (
                    "A library management system helps manage "
                    "books, students, issue records and returns."
                )

            else:

                answer = (
                    "This is the AI Library Assistant. "
                    "For advanced answers, connect a Gemini API "
                    "inside this project."
                )

            st.success("AI Answer")

            st.write(answer)


# =========================================================
# AI SUMMARY
# =========================================================

elif menu == "📝 AI Summary":

    st.title("📝 AI Book Summary")

    text = st.text_area(
        "Enter book content",
        height=250
    )

    if st.button("📝 Generate Summary"):

        if not text.strip():

            st.warning(
                "Please enter some text."
            )

        else:

            words = text.split()

            summary = " ".join(words[:100])

            st.success("Summary")

            st.write(
                summary + ("..." if len(words) > 100 else "")
            )


# =========================================================
# RECOMMENDATIONS
# =========================================================

elif menu == "⭐ Recommendations":

    st.title("⭐ Book Recommendations")

    interest = st.selectbox(
        "What do you want to learn?",
        [
            "Python",
            "Artificial Intelligence",
            "Data Science",
            "Computer Science",
            "Cyber Security",
            "Software Engineering",
            "Database"
        ]
    )

    if st.button("⭐ Recommend Books"):

        books = get_books()

        results = [
            book for book in books
            if interest.lower() in
            book[3].lower()
            or interest.lower() in
            book[1].lower()
        ]

        if results:

            for book in results:

                st.success(
                    f"📖 {book[1]} — {book[2]}"
                )

        else:

            st.info(
                "No matching books found in the library."
            )


# =========================================================
# QUIZ GENERATOR
# =========================================================

elif menu == "❓ Quiz Generator":

    st.title("❓ AI Quiz Generator")

    topic = st.text_input(
        "Enter Quiz Topic"
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )

    if st.button("❓ Generate Quiz"):

        if not topic.strip():

            st.warning(
                "Enter a topic first."
            )

        else:

            questions = [
                (
                    f"What is {topic}?",
                    [
                        "A programming concept",
                        "A database",
                        "A computer network",
                        "None of these"
                    ],
                    0
                ),
                (
                    f"Which is important when learning {topic}?",
                    [
                        "Practice",
                        "Ignoring examples",
                        "Never testing",
                        "None"
                    ],
                    0
                ),
                (
                    f"Where can {topic} be used?",
                    [
                        "Technology",
                        "Education",
                        "Software",
                        "All of these"
                    ],
                    3
                )
            ]

            score = 0

            for i, (question, options, answer) in enumerate(
                questions
            ):

                st.subheader(
                    f"{i + 1}. {question}"
                )

                selected = st.radio(
                    "Choose an answer:",
                    options,
                    key=f"quiz_{i}"
                )

                if selected == options[answer]:
                    score += 1

            st.info(
                f"Quiz Difficulty: {difficulty}"
            )

            if st.button("🏆 Check Score"):

                st.success(
                    f"Your score: {score}/{len(questions)}"
                )


# =========================================================
# PDF CHAT
# =========================================================

elif menu == "📄 PDF Chat":

    st.title("📄 Chat with PDF")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"]
    )

    if uploaded_file:

        st.success(
            f"Uploaded: {uploaded_file.name}"
        )

        question = st.text_input(
            "Ask a question about the PDF"
        )

        if st.button("🔍 Ask PDF"):

            st.info(
                "PDF uploaded successfully. "
                "Connect a PDF text extraction + Gemini "
                "module for AI-based answers."
            )


# =========================================================
# LOGIN
# =========================================================

elif menu == "👤 Login":

    st.title("👤 Admin Login")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("🔐 Login"):

        if (
            username == "admin"
            and password == "admin123"
        ):

            st.success(
                "✅ Login Successful!"
            )

        else:

            st.error(
                "❌ Invalid username or password."
            )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "© 2026 AI Smart Library Assistant | "
    "Python + Streamlit + SQLite"
)