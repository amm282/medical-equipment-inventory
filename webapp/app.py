import os
import psycopg2
#Allows python to communicate with database
# Changed this line from flask import Flask, render_template
#Allows flask to process form submissions
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)


# Connect to our PostgreSQL database
def get_db_connection():
# Connect using name username, password and server hostname
    connection = psycopg2.connect(
        host=os.environ.get("DB_HOST", "equipment-db"),
        database=os.environ.get("DB_NAME", "equipment_inventory"),
        user=os.environ.get("DB_USER", "inventory_admin"),
        password=os.environ["DB_PASSWORD"]
    )
    return connection


# Home page
@app.route("/")
# What to do when home page is opened 
# Eg http://localhost:5000/
def index():
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            equipment.equipment_id,
            equipment.equipment_type,
            equipment.manufacturer,
            equipment.model,
            offices.office_name,
            rooms.room_name
        FROM equipment
        LEFT JOIN rooms ON equipment.room_id = rooms.room_id
        LEFT JOIN offices ON rooms.office_id = offices.office_id
        ORDER BY equipment.equipment_id;
    """)
    # Join only displays equipment that has a matching room 
    # Left room dissplays all equipment even if its room hasnt been designed

    #Adding 
    equipment = cursor.fetchall()
    # Retrieve rooms and their office names
    cursor.execute("""
    SELECT
        rooms.room_id,
        offices.office_name,
        rooms.room_name
    FROM rooms
    JOIN offices ON rooms.office_id = offices.office_id
    ORDER BY offices.office_name, rooms.room_name;
    """)

    rooms = cursor.fetchall()

    cursor.close()
    connection.close()

    ## Replaced this with below return render_template("index.html", equipment=equipment)
    return render_template("index.html", equipment=equipment, rooms=rooms)


## Added below to make interactive 
# Add new equipment to the database
@app.route("/add", methods=["POST"])
# Creates flask route that accepts info submitted through HTML form 
#POST meeans browser is sending info to the server 
def add_equipment():

    # Get information submitted through the form
    equipment_type = request.form["equipment_type"]
    manufacturer = request.form["manufacturer"]
    model = request.form["model"]
    serial_number = request.form["serial_number"]
    room_id = request.form["room_id"]

    # Connect to PostgreSQL
    connection = get_db_connection()
    cursor = connection.cursor()

    # Insert the new equipment record
    cursor.execute("""
        INSERT INTO equipment (
            equipment_type,
            manufacturer,
            model,
            serial_number,
            room_id
        )
        VALUES (%s, %s, %s, %s, %s);
    """, (
        equipment_type,
        manufacturer,
        model,
        serial_number,
        room_id
    ))

    # Save the changes
    connection.commit()

    # Close the database connection
    cursor.close()
    connection.close()

    # Return to the inventory page
    return redirect(url_for("index"))

##Added code below for edit.html
# Edit an existing equipment record
@app.route("/edit/<int:equipment_id>", methods=["GET", "POST"])
def edit_equipment(equipment_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        # Get the updated information from the form
        equipment_type = request.form["equipment_type"]
        manufacturer = request.form["manufacturer"]
        model = request.form["model"]
        serial_number = request.form["serial_number"]
        room_id = request.form["room_id"]

        # Update the equipment record
        cursor.execute("""
            UPDATE equipment
            SET equipment_type = %s,
                manufacturer = %s,
                model = %s,
                serial_number = %s,
                room_id = %s
            WHERE equipment_id = %s;
        """, (
            equipment_type,
            manufacturer,
            model,
            serial_number,
            room_id,
            equipment_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("index"))

    # Retrieve the existing equipment information
    cursor.execute("""
        SELECT
            equipment_id,
            equipment_type,
            manufacturer,
            model,
            serial_number,
            room_id
        FROM equipment
        WHERE equipment_id = %s;
    """, (equipment_id,))

    equipment = cursor.fetchone()

    if equipment is None:
        cursor.close()
        connection.close()
        return "Equipment not found", 404

    # Retrieve available rooms
    cursor.execute("""
        SELECT
            rooms.room_id,
            offices.office_name,
            rooms.room_name
        FROM rooms
        JOIN offices ON rooms.office_id = offices.office_id
        ORDER BY offices.office_name, rooms.room_name;
    """)

    rooms = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("edit.html", equipment=equipment, rooms=rooms)



# Delete an equipment record
@app.route("/delete/<int:equipment_id>", methods=["POST"])
def delete_equipment(equipment_id):

    # Connect to PostgreSQL
    connection = get_db_connection()
    cursor = connection.cursor()

    # Delete the selected equipment
    cursor.execute("""
        DELETE FROM equipment
        WHERE equipment_id = %s;
    """, (equipment_id,))

    # Save the changes
    connection.commit()

    # Close the connection
    cursor.close()
    connection.close()

    # Return to the inventory page
    return redirect(url_for("index"))

# Added to Display equipment maintenance records
@app.route("/maintenance")
# Crreates new page in our flask application
def maintenance():

    # Connect to PostgreSQL
    connection = get_db_connection()
    cursor = connection.cursor()

    # Retrieve maintenance records and their equipment information
    cursor.execute("""
        SELECT
            maintenance.maintenance_id,
            equipment.equipment_type,
            equipment.manufacturer,
            equipment.model,
            maintenance.issue_description,
            maintenance.date_reported,
            maintenance.maintenance_status,
            maintenance.repair_cost,
            maintenance.resolution_notes
        FROM maintenance
        JOIN equipment
            ON maintenance.equipment_id = equipment.equipment_id
        ORDER BY maintenance.maintenance_id;
    """)

    maintenance_records = cursor.fetchall()

    #Added to Retrieve equipment information for the dropdown  and make maintenance page interavtive
    cursor.execute("""
        SELECT
            equipment_id,
            equipment_type,
            manufacturer,
            model
        FROM equipment
        ORDER BY equipment_type, manufacturer;
    """)

    equipment_list = cursor.fetchall()

    cursor.close()
    connection.close()

    # Send the maintenance records to our HTML page
    #  Below got replaced
    #return render_template(
        #"maintenance.html",
        #maintenance_records=maintenance_records
    #)
    return render_template(
        "maintenance.html",
        maintenance_records=maintenance_records,
        equipment_list=equipment_list
    )


    ############# Add a new maintenance record
@app.route("/maintenance/add", methods=["POST"])
def add_maintenance():

    # Retrieve information from the HTML form
    equipment_id = request.form["equipment_id"]
    issue_description = request.form["issue_description"]
    date_reported = request.form["date_reported"]
    maintenance_status = request.form["maintenance_status"]
    repair_cost = request.form["repair_cost"]
    resolution_notes = request.form["resolution_notes"]

    # Convert empty optional fields to NULL
    repair_cost = repair_cost if repair_cost else None
    resolution_notes = resolution_notes if resolution_notes else None

    # Connect to PostgreSQL
    connection = get_db_connection()
    cursor = connection.cursor()

    # Insert the maintenance record
    cursor.execute("""
        INSERT INTO maintenance (
            equipment_id,
            issue_description,
            date_reported,
            maintenance_status,
            repair_cost,
            resolution_notes
        )
        VALUES (%s, %s, %s, %s, %s, %s);
    """, (
        equipment_id,
        issue_description,
        date_reported,
        maintenance_status,
        repair_cost,
        resolution_notes
    ))

    # Save changes to the database
    connection.commit()

    # Close the connection
    cursor.close()
    connection.close()

    # Return to the maintenance page
    return redirect(url_for("maintenance"))

    # Edit an existing maintenance record
@app.route("/maintenance/edit/<int:maintenance_id>", methods=["GET", "POST"])
## Creates dynamic URL for each maintenance record
def edit_maintenance(maintenance_id):

    # Connect to PostgreSQL
    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether the user submitted the edit form
    if request.method == "POST":

        # Get updated information from the form
        issue_description = request.form["issue_description"]
        date_reported = request.form["date_reported"]
        maintenance_status = request.form["maintenance_status"]
        repair_cost = request.form["repair_cost"]
        resolution_notes = request.form["resolution_notes"]

        # Convert empty optional fields to NULL
        repair_cost = repair_cost if repair_cost else None
        resolution_notes = resolution_notes if resolution_notes else None

        # Update the maintenance record
        cursor.execute("""
            UPDATE maintenance
            SET issue_description = %s,
                date_reported = %s,
                maintenance_status = %s,
                repair_cost = %s,
                resolution_notes = %s
            WHERE maintenance_id = %s;
        """, (
            issue_description,
            date_reported,
            maintenance_status,
            repair_cost,
            resolution_notes,
            maintenance_id
        ))

        # Save changes
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("maintenance"))

    # Retrieve the existing maintenance record
    cursor.execute("""
        SELECT
            maintenance.maintenance_id,
            equipment.equipment_type,
            equipment.manufacturer,
            equipment.model,
            maintenance.issue_description,
            maintenance.date_reported,
            maintenance.maintenance_status,
            maintenance.repair_cost,
            maintenance.resolution_notes
        FROM maintenance
        JOIN equipment
            ON maintenance.equipment_id = equipment.equipment_id
        WHERE maintenance.maintenance_id = %s;
    """, (maintenance_id,))

    record = cursor.fetchone()

    # Handle a maintenance record that doesn't exist
    if record is None:
        cursor.close()
        connection.close()
        return "Maintenance record not found", 404

    cursor.close()
    connection.close()

    # Display the edit maintenance page
    return render_template("edit_maintenance.html", record=record)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)