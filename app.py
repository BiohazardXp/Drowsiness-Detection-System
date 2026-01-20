from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, init_db, Admin, Driver, Truck, DrowsinessEvent, DriverTruckMapping
from drowsiness_detector import start_drowsiness_detection
import os
import threading

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///drowsiness.db'
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['UPLOAD_FOLDER'] = 'screenshots'

# Initialize the database
init_db(app)

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    admin = Admin.query.filter_by(username=username, password=password).first()
    driver = Driver.query.filter_by(name=username, employee_id=password).first()
    if admin:
        session['user'] = username
        session['is_admin'] = True
        return redirect(url_for('admin_dashboard'))
    elif driver:
        session['user'] = username
        session['driver_id'] = driver.id
        session['is_admin'] = False
        # Start drowsiness detection for the driver in a separate thread
        threading.Thread(target=start_drowsiness_detection, args=(app, driver.id, app.config['UPLOAD_FOLDER'], on_detection_exit)).start()
        return redirect(url_for('driver_dashboard'))
    else:
        return redirect(url_for('index'))

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    return render_template('admin_dashboard.html')

@app.route('/add_driver', methods=['GET', 'POST'])
def add_driver():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form['name']
        employee_id = request.form['employee_id']
        new_driver = Driver(name=name, employee_id=employee_id)
        db.session.add(new_driver)
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('add_driver.html')

@app.route('/edit_driver/<int:driver_id>', methods=['GET', 'POST'])
def edit_driver(driver_id):
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    driver = Driver.query.get_or_404(driver_id)
    if request.method == 'POST':
        driver.name = request.form['name']
        driver.employee_id = request.form['employee_id']
        db.session.commit()
        return redirect(url_for('view_drivers'))
    return render_template('edit_driver.html', driver=driver)

@app.route('/delete_driver/<int:driver_id>')
def delete_driver(driver_id):
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    driver = Driver.query.get_or_404(driver_id)
    db.session.delete(driver)
    db.session.commit()
    return redirect(url_for('view_drivers'))

@app.route('/add_truck', methods=['GET', 'POST'])
def add_truck():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form['name']
        license_plate = request.form['license_plate']
        new_truck = Truck(name=name, license_plate=license_plate)
        db.session.add(new_truck)
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('add_truck.html')

@app.route('/edit_truck/<int:truck_id>', methods=['GET', 'POST'])
def edit_truck(truck_id):
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    truck = Truck.query.get_or_404(truck_id)
    if request.method == 'POST':
        truck.name = request.form['name']
        truck.license_plate = request.form['license_plate']
        db.session.commit()
        return redirect(url_for('view_trucks'))
    return render_template('edit_truck.html', truck=truck)

@app.route('/delete_truck/<int:truck_id>')
def delete_truck(truck_id):
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    truck = Truck.query.get_or_404(truck_id)
    db.session.delete(truck)
    db.session.commit()
    return redirect(url_for('view_trucks'))

@app.route('/view_drivers', methods=['GET', 'POST'])
def view_drivers():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    search_query = request.form.get('search', '')
    if search_query:
        drivers = Driver.query.filter(
            Driver.name.ilike(f'%{search_query}%') |
            Driver.employee_id.ilike(f'%{search_query}%')
        ).all()
    else:
        drivers = Driver.query.all()
    return render_template('view_drivers.html', drivers=drivers)

@app.route('/view_trucks', methods=['GET', 'POST'])
def view_trucks():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    search_query = request.form.get('search', '')
    if search_query:
        trucks = Truck.query.filter(
            Truck.name.ilike(f'%{search_query}%') |
            Truck.license_plate.ilike(f'%{search_query}%')
        ).all()
    else:
        trucks = Truck.query.all()
    return render_template('view_trucks.html', trucks=trucks)

@app.route('/map_driver_to_truck', methods=['GET', 'POST'])
def map_driver_to_truck():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    if request.method == 'POST':
        driver_id = request.form['driver_id']
        truck_id = request.form['truck_id']
        mapping = DriverTruckMapping(driver_id=driver_id, truck_id=truck_id)
        db.session.add(mapping)
        db.session.commit()
        return redirect(url_for('view_mappings'))
    drivers = Driver.query.all()
    trucks = Truck.query.all()
    return render_template('map_driver_to_truck.html', drivers=drivers, trucks=trucks)

@app.route('/view_mappings', methods=['GET', 'POST'])
def view_mappings():
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    search_query = request.form.get('search', '')
    if search_query:
        mappings = DriverTruckMapping.query.join(Driver).filter(
            Driver.name.ilike(f'%{search_query}%')
        ).all()
    else:
        mappings = DriverTruckMapping.query.all()
    return render_template('view_mappings.html', mappings=mappings)

@app.route('/driver_events/<int:driver_id>')
def driver_events(driver_id):
    if 'user' not in session or not session.get('is_admin'):
        return redirect(url_for('index'))
    events = DrowsinessEvent.query.filter_by(driver_id=driver_id).all()
    return render_template('driver_events.html', events=events)

@app.route('/driver_dashboard')
def driver_dashboard():
    if 'user' not in session or session.get('is_admin'):
        return redirect(url_for('index'))
    return render_template('driver_dashboard.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('is_admin', None)
    session.pop('driver_id', None)
    return redirect(url_for('index'))

def on_detection_exit():
    # Callback function to handle detection exit
    with app.app_context():
        session.clear()
        flash('Drowsiness detection has ended. You have been logged out.')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
