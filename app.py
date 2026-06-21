from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "secretkey"

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Sathmivalli@1234",
    database="ecommerce_db"
)

def get_cursor():
    return db.cursor(dictionary=True, buffered=True)

# Simple cart
cart = []

# Home Page
@app.route('/')
def home():
    cur = get_cursor()
    cur.execute("SELECT * FROM products")
    products = cur.fetchall()
    return render_template('index.html', products=products)

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        fullname = request.form['fullname']
        email = request.form['email']
        password = request.form['password']

        cur = get_cursor()

        cur.execute(
            """
            INSERT INTO users (fullname, email, password)
            VALUES (%s, %s, %s)
            """,
            (fullname, email, password)
        )

        db.commit()

        flash("Registration Successful")
        return redirect('/login')

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cur = get_cursor()

        cur.execute(
            """
            SELECT * FROM users
            WHERE email=%s AND password=%s
            """,
            (email, password)
        )

        user = cur.fetchone()

        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            flash("Login Successful")
            return redirect('/')

        flash("Invalid Email or Password")

    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# Add to Cart
@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    cart.append(id)
    flash("Product Added To Cart")
    return redirect('/')

# View Cart
@app.route('/cart')
def view_cart():

    cur = get_cursor()

    products = []
    total = 0

    for pid in cart:

        cur.execute(
            "SELECT * FROM products WHERE id=%s",
            (pid,)
        )

        product = cur.fetchone()

        if product:
            products.append(product)
            total += float(product['price'])

    return render_template(
        'cart.html',
        products=products,
        total=total
    )

# Checkout
@app.route('/checkout')
def checkout():

    if 'user_id' not in session:
        flash("Please Login First")
        return redirect('/login')

    cur = get_cursor()

    total = 0
    products = []

    for pid in cart:

        cur.execute(
            "SELECT * FROM products WHERE id=%s",
            (pid,)
        )

        product = cur.fetchone()

        if product:
            products.append(product)
            total += float(product['price'])

    cur.execute(
        """
        INSERT INTO orders(user_id,total_amount)
        VALUES(%s,%s)
        """,
        (session['user_id'], total)
    )

    db.commit()

    cart.clear()

    flash("Order Placed Successfully")

    return redirect('/')

@app.route('/orders')
def orders():

    if 'user_id' not in session:
        return redirect('/login')

    cur = get_cursor()

    cur.execute(
        """
        SELECT * FROM orders
        WHERE user_id=%s
        """,
        (session['user_id'],)
    )

    orders = cur.fetchall()

    return render_template(
        'orders.html',
        orders=orders
    )

@app.route('/admin')
def admin():

    if session.get('role') != 'admin':
        return redirect('/')

    cur = get_cursor()
    cur.execute("SELECT * FROM products")

    products = cur.fetchall()

    return render_template(
        'admin.html',
        products=products
    )

@app.route('/add_product', methods=['POST'])
def add_product():

    cur = get_cursor()

    cur.execute(
        """
        INSERT INTO products
        (product_name,description,price,image_url)
        VALUES(%s,%s,%s,%s)
        """,
        (
            request.form['product_name'],
            request.form['description'],
            request.form['price'],
            request.form['image_url']
        )
    )

    db.commit()

    flash("Product Added Successfully")

    return redirect('/admin')

@app.route('/delete_product/<int:id>')
def delete_product(id):

    cur = get_cursor()

    cur.execute(
        "DELETE FROM products WHERE id=%s",
        (id,)
    )

    db.commit()

    flash("Product Deleted")

    return redirect('/admin')

# Run App
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080, debug=True)