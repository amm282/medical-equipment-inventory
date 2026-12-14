# Medical Equipment Inventory Management System

## 1. Project Overview

For my IT610 project, I created a medical equipment inventory system using Docker, PostgreSQL, Python, and Flask.

The idea came from my job, where we have medical equipment spread across multiple offices. I wanted to create a system that would make it easier to keep track of equipment, where it's located, and any maintenance or repairs needed.

The application allows users to add, view, edit, and delete equipment. It also has a maintenance section where users can record equipment problems, repair costs, and update the status of repairs.

For this project, I used sample equipment information instead of actual company data.

## 2. Project Objectives

The main goals of this project were to:

1. Create a database to store medical equipment information.
2. Use Docker to run the database and web application.
3. Connect the two containers using Docker Compose.
4. Allow users to add, view, edit, and delete equipment.
5. Create a section for tracking equipment maintenance.
6. Use Docker volumes to prevent data loss when containers are removed.
7. Create database backups and test restoring the data.
8. Document how to install and maintain the system.

## 3. System Architecture

The system uses two Docker containers.

**equipment-web:** This container runs the Flask application, which is what users see and interact with through their browser.

**equipment-db:** This container runs PostgreSQL, which stores all the equipment and maintenance information.

Both containers communicate through a Docker network created by Docker Compose.

I also created a Docker volume called `equipment-db-data` to store the database information. This allows the data to remain even if the containers are stopped or removed.

### Database Structure

The database contains five tables:

| Table | Purpose |
|---|---|
| Offices | Stores the different clinic locations |
| Rooms | Stores the rooms within each office |
| Equipment | Stores information about each device |
| Maintenance | Tracks equipment problems and repairs |
| Transfers | Stores information about equipment being moved |

The tables are connected using primary keys and foreign keys. This allows us to link equipment to specific rooms and offices, as well as keep track of its maintenance history.

The Transfers table has been created, but the feature for recording transfers through the webpage hasn't been added yet.

## 4. Installation and Configuration

### Requirements

Before running the application, the following software needs to be installed:

- Docker Desktop
- Docker Compose
- VS Code (optional, for editing the files)

### Installation

**Step 1: Download the project**

Download or clone the project files and open the `eq-inv` folder.

**Step 2: Configure the database**

Create a file called `.env` in the main project folder.

Add the following line:

`DB_PASSWORD=your_password_here`

This password is used by PostgreSQL and the Flask application to connect to the database.

**Step 3: Start the application**

Open a terminal inside the project folder and run:

`docker compose up -d --build`

This command builds the Flask application and starts both the PostgreSQL and Flask containers.

Docker Compose also creates the network that allows the containers to communicate.

**Step 4: Verify the containers**

Run:

`docker compose ps`

Both containers should be running, and the PostgreSQL container should show a healthy status.

**Step 5: Open the application**

Open a browser and go to:

`http://localhost:5000`

The medical equipment inventory page should appear.

### Configuration

The application uses two Docker containers:

- `equipment-web` — Runs Flask on port 5000.
- `equipment-db` — Runs PostgreSQL 17.

The database information is stored in the Docker volume `equipment-db-data`.

The database tables are created using the `database/init.sql` file when PostgreSQL initializes an empty data directory.

The `.env` file stores the database password and should not be uploaded to a public GitHub repository.

**Note:** If the database has already been initialized, changing the password in `.env` will not automatically change the existing PostgreSQL user's password.


## 5. How to Use the Application

Once the application is running, open a browser and go to:

`http://localhost:5000`

### Equipment Inventory

The main page displays all the equipment stored in the database, including its manufacturer, model, and location.

**Adding Equipment**

To add new equipment, fill out the Add New Equipment form at the top of the page.

Enter the equipment type, manufacturer, model, serial number, and select the room where it's located.

Click Add Equipment to save the information to the database.

**Editing Equipment**

To update equipment information, click Edit next to the equipment you want to change.

Make the necessary changes and click Save Changes. The updated information will appear on the main inventory page.

**Deleting Equipment**

To remove equipment, click Delete next to its record.

A confirmation message will appear before the equipment is deleted.

Equipment with existing maintenance or transfer records cannot be deleted because of the database's foreign key restrictions.

### Maintenance Records

To access the maintenance section, click View Maintenance Records on the main inventory page.

This page displays equipment problems, maintenance status, repair costs, and resolution notes.

**Adding Maintenance Records**

Use the Add Maintenance Record form to select the equipment, describe the issue, enter the date, and select a maintenance status.

Repair costs and resolution notes can also be added if available.

Click Add Maintenance Record to save the information.

**Editing Maintenance Records**

Click Edit next to an existing maintenance record.

From here, you can update the issue description, maintenance status, repair cost, and resolution notes.

Click Save Changes to update the database.

### Equipment Transfers

The database includes a table for recording equipment transfers, but this feature has not yet been added to the web application.

## 6. Database Backup and Recovery

### Database Backup

To prevent data loss, I created a backup of the PostgreSQL database using `pg_dump`.

First, I created a folder called `backups` in the project directory.

I then ran:

`docker exec equipment-db pg_dump -U inventory_admin -d equipment_inventory -F c -f /tmp/equipment_backup.dump`

This command creates a backup of the database inside the PostgreSQL container.

Next, I copied the backup to my computer using:

`docker cp equipment-db:/tmp/equipment_backup.dump ./backups/equipment_backup.dump`

This stores the backup in the project's `backups` folder instead of keeping the only copy inside the container.

### Verifying the Backup

To check that the backup was created correctly, I ran:

`docker exec equipment-db pg_restore -l /tmp/equipment_backup.dump`

This displayed the contents of the backup, including all five database tables.

### Database Recovery

To test restoring the database, I created a separate test database using:

`docker exec equipment-db createdb -U inventory_admin equipment_inventory_test`

I then restored the backup using:

`docker exec equipment-db pg_restore -U inventory_admin -d equipment_inventory_test --no-owner --no-privileges --exit-on-error /tmp/equipment_backup.dump`

This restored the database tables and records into the test database without affecting the original database.

### Verifying the Recovery

After restoring the backup, I compared the number of equipment and maintenance records in both databases.

| Table | Original Database | Restored Database |
|---|---|---|
| Equipment | 7 | 7 |
| Maintenance | 1 | 1 |

Both databases had matching record counts, and all five tables were restored successfully.

This showed that the backup could be restored and that the expected number of records was recovered.

### Data Persistence

I also tested whether the database would keep its information after restarting the Docker containers.

I stopped the containers using:

`docker compose stop`

Then restarted them using:

`docker compose start`

After restarting, I checked the database and confirmed that all 7 equipment records were still there.

This worked because PostgreSQL stores its information in the Docker volume `equipment-db-data`.

The Docker volume keeps the database information separate from the container itself.

### Backup Limitations

The backup was stored locally on my computer. For an actual company environment, backups should also be stored securely in a separate location.

The recovery test confirmed that the database could be restored, although matching record counts alone does not verify that every individual record is identical.

## 7. System Maintenance and Troubleshooting

### Checking Container Status

To check whether the application is running, I use:

`docker compose ps`

This displays the status of both the Flask and PostgreSQL containers.

The `equipment-db` container should show a healthy status, while `equipment-web` should be running.

### Checking Container Logs

If something isn't working, I can check the container logs to see what might be causing the problem.

To check the Flask application logs:

`docker compose logs web`

To check the PostgreSQL database logs:

`docker compose logs db`

These commands can help identify errors with the application or database connection.

### Restarting the Application

If I need to restart the containers, I can run:

`docker compose restart`

This restarts both containers without deleting the database information.

To stop the application:

`docker compose stop`

To start it again:

`docker compose start`

### Updating the Application

If I make changes to the Python or HTML files, I need to rebuild the Flask Docker image.

I can do this by running:

`docker compose up -d --build`

This rebuilds the application and starts the updated containers.

The PostgreSQL data remains stored in the Docker volume.

### Troubleshooting

During this project, I encountered a few issues while setting up the application.

**Port 5000 Already in Use**

When I first tried starting the Flask container, Docker returned an error saying that port 5000 was already allocated.

This happened because another Docker container from a previous assignment was using the same port.

I used:

`docker ps`

This showed which containers were running and what ports they were using.

After identifying the other container, I stopped it using:

`docker stop frog-app`

I then restarted the inventory application using:

`docker compose up -d`

This resolved the port conflict.

**Python Indentation Errors**

While adding the edit equipment feature, I ran into indentation errors in `app.py`.

Python uses indentation to determine which lines belong inside a function.

I fixed the errors by making sure the code inside the functions was indented correctly.

**Database Connection Problems**

If the webpage cannot retrieve equipment information, I would first check whether PostgreSQL is running:

`docker compose ps`

I would then check the Flask and PostgreSQL logs for errors.

I would also verify that the database settings in `.env` and `compose.yaml` match.

### Regular Maintenance

To keep the application running properly, I would regularly check the container status, review error logs, create database backups, and test that the backups can be restored.

I would also check for software updates and rebuild the application when necessary.

Before making major changes, I would create a database backup in case something goes wrong.