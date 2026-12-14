CREATE TABLE offices (
-- Creates table named offices
    office_id SERIAL PRIMARY KEY,
    -- unique identifier for each office and the column name
    -- serial generates a new number wehen we add a new office 
    office_name VARCHAR(100) NOT NULL
    -- stores the office name
);

INSERT INTO offices (office_name)
-- add records to the table in the office_name 
VALUES
-- what to be added to the table
    ('Cliffside Park'),
    ('Dover'),
    ('Union');

SELECT * FROM offices;
-- retrieve all the info stored in the offices table (* means all columns)

----------------------------------------------------------

CREATE TABLE rooms (
-- Create the rooms table
    room_id SERIAL PRIMARY KEY,
    -- unique id for the rooms just like for offices
    office_id INTEGER NOT NULL,
    -- stores the id of the office that the room belongs to 
    -- eg dover id is 2 all rooms in dover will reference 2
    room_name VARCHAR(100) NOT NULL,
    FOREIGN KEY (office_id) REFERENCES offices(office_id)
    -- foreign key connects one table to another
);


INSERT INTO rooms (office_id, room_name)
--  adding the room info here
VALUES
    (1, 'Workup Room 1'),
    (1, 'Workup Room 2'),
    (1, 'Exam Room 1'),
    (1, 'Exam Room 2'),
    (2, 'Testing'),
    (2, 'Exam Room 1'),
    (2, 'Exam Room 2'),
    (3, 'Testing'),
    (3, 'Workup Room 1'),
    (3, 'Exam Room 1');

SELECT * FROM rooms;

------------------------------------------------------------------------------

CREATE TABLE equipment (
-- Creating equipment table
    equipment_id SERIAL PRIMARY KEY,
    -- Means every piece of equipment will get its own ID
    --eg 1 OCT
    -- 2  OPTOS
    --ID stays with equipment even if it moves to new room or office 
    room_id INTEGER REFERENCES rooms(room_id),
    -- connects each piece of equipment to a room in rooms table
    -- eg room_id = 5 is Dovers testing room so we can assign equipment to that room id
    equipment_type VARCHAR(100) NOT NULL,
    manufacturer VARCHAR(100),
    model VARCHAR(100),
    serial_number VARCHAR(100),
    equipment_condition VARCHAR(100),
    operational_status VARCHAR(50) DEFAULT 'Not Verified',
    notes TEXT
);

-- Dummy Data for equipment
INSERT INTO equipment (
    room_id,
    equipment_type,
    manufacturer,
    model,
    serial_number,
    equipment_condition,
    operational_status,
    notes
)
VALUES
    (5, 'Retinal Camera', 'Optos', 'Daytona',
     'DEMO-001', 'Good', 'Operational', NULL),

    (5, 'OCT', 'ZEISS', 'Cirrus 4000',
     'DEMO-002', 'Good', 'Operational', NULL),

    (6, 'Exam Chair', 'Reliance', '880H',
     'DEMO-003', 'Needs Inspection', 'Not Verified',
     'Chair makes noise when reclining');

SELECT * FROM equipment;
-- Display all equipment records

-------------------------------------------------------------------

CREATE TABLE maintenance (
-- Create the maintenance table 
    maintenance_id SERIAL PRIMARY KEY,
    -- every maintenance record recieves its own unique identifier 
    -- maintenance record 1 documents broken slit lmap 
    -- maintenance record 2 docuements malfunctioning exam chair etc 
    equipment_id INTEGER NOT NULL REFERENCES equipment(equipment_id),
    -- Connecvts each maintenance record to a specific piece of equipment 
    -- one piece of equipment can have multiple maintenance records 
    issue_description TEXT NOT NULL,
    date_reported DATE,
    -- Stores the date an issue was reported
    maintenance_status VARCHAR(50) DEFAULT 'Open',
    repair_cost DECIMAL(10,2),
    -- This stores monetary values with 2 decimal places
    resolution_notes TEXT
);

INSERT INTO maintenance (
    -- Sample maintenance record for the exam chair in Dover
    equipment_id,
    issue_description,
    date_reported,
    maintenance_status,
    repair_cost,
    resolution_notes
)
VALUES (
    3,
    'Chair makes noise when reclining',
    '2026-12-10',
    'Open',
    NULL,
    NULL
);

-- Display all maintenance records
SELECT * FROM maintenance;

---------------------------------------------------------------------

-- Create the equipment transfers table
CREATE TABLE transfers (
    transfer_id SERIAL PRIMARY KEY,
    equipment_id INTEGER NOT NULL REFERENCES equipment(equipment_id),
    from_room_id INTEGER REFERENCES rooms(room_id),
    to_room_id INTEGER REFERENCES rooms(room_id),
    transfer_date DATE NOT NULL,
    transfer_reason TEXT,
    notes TEXT
);

-- Insert a fictional equipment transfer
INSERT INTO transfers (
    equipment_id,
    from_room_id,
    to_room_id,
    transfer_date,
    transfer_reason,
    notes
)
VALUES (
    1,
    1,
    5,
    '2026-12-01',
    'Equipment relocation',
    'Transferred to support testing operations'
);

-- Display all equipment transfers
SELECT * FROM transfers;