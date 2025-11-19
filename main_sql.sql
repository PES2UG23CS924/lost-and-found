show databases;
create database LostandFound;
use lostandfound;


CREATE TABLE Person (
    Person_ID INT PRIMARY KEY AUTO_INCREMENT,
    FName VARCHAR(50) NOT NULL,
	MName VARCHAR(50) NOT NULL,
    LName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Phone VARCHAR(20) UNIQUE,
    DOB DATE NOT NULL,
    Role ENUM('Student','Staff','Admin','Visitor') NOT NULL DEFAULT 'Visitor'
);
DESC person;

CREATE TABLE Location (
    Location_ID INT PRIMARY KEY AUTO_INCREMENT,
    Location_Name VARCHAR(100) NOT NULL UNIQUE
);
DESC location;

CREATE TABLE Item (
    Item_ID INT PRIMARY KEY AUTO_INCREMENT,
    Name VARCHAR(100) NOT NULL,
    Description TEXT,
    Category VARCHAR(50) NOT NULL,
    Stores VARCHAR(50),
    Photo VARCHAR(255),
    Date_Registered DATE NOT NULL,
    Location_ID INT NOT NULL,
    FOREIGN KEY (Location_ID) REFERENCES Location(Location_ID)
);
DESC item;

CREATE TABLE Found_Record (
    Found_ID INT PRIMARY KEY AUTO_INCREMENT,
    Person_ID INT NOT NULL,
    FoundDate DATE ,
    Claim_Duration INT NOT NULL ,
    Item_ID INT NOT NULL UNIQUE,           
    FOREIGN KEY (Person_ID) REFERENCES Person(Person_ID),
    FOREIGN KEY (Item_ID) REFERENCES Item(Item_ID)
);
DESC found_record;

CREATE TABLE Claim (
    Claim_ID INT PRIMARY KEY AUTO_INCREMENT,
    Item_ID INT NOT NULL,
    Date DATE NOT NULL ,
    Status ENUM('Pending','Approved','Rejected') NOT NULL DEFAULT 'Pending',
    Handed_To VARCHAR(100),
    FOREIGN KEY (Item_ID) REFERENCES Item(Item_ID)
);
DESC Claim;

CREATE TABLE LostFoundDept (
    Dept_ID INT PRIMARY KEY AUTO_INCREMENT,
    Dept_Name VARCHAR(100) NOT NULL UNIQUE,
    Office_Location VARCHAR(100) NOT NULL,
    Contact VARCHAR(50) NOT NULL
);
DESC lostfounddept;

CREATE TABLE Report (
    Report_ID INT PRIMARY KEY AUTO_INCREMENT,
    Report_Date DATE NOT NULL ,
    Found_ID INT NOT NULL,
    Dept_ID INT NOT NULL,
    FOREIGN KEY (Found_ID) REFERENCES Found_Record(Found_ID),
    FOREIGN KEY (Dept_ID) REFERENCES LostFoundDept(Dept_ID)
);
DESC report;

INSERT INTO Person (FName, MName, LName, Email, Phone, DOB, Role) VALUES
('Alice', 'Marie', 'Johnson', 'alice.johnson@example.com', '1111111111', '1995-05-20', 'Student'),
('Bob', 'Edward', 'Smith', 'bob.smith@example.com', '2222222222', '1990-11-10', 'Staff'),
('Charlie', 'Lee', 'Brown', 'charlie.brown@example.com', '3333333333', '1988-03-15', 'Admin'),
('Diana', 'Rose', 'Clark', 'diana.clark@example.com', '4444444444', '1997-09-05', 'Visitor'),
('Ethan', 'James', 'Wright', 'ethan.wright@example.com', '5555555555', '1992-01-22', 'Student');
SELECT * FROM Person;

INSERT INTO Location (Location_Name) VALUES
('Library'),
('Cafeteria'),
('Gymnasium'),
('Auditorium'),
('Main Office');
SELECT * FROM Location;

INSERT INTO Item (Name, Description, Category, Stores, Photo, Date_Registered, Location_ID) VALUES
('Black Backpack', 'Contains textbooks and notes', 'Bag', 'Shelf A1', 'backpack.jpg', '2025-09-01', 1),
('iPhone 13', 'Silver, cracked screen', 'Electronics', 'Locker 2', 'iphone.jpg', '2025-09-02', 2),
('Water Bottle', 'Blue reusable bottle', 'Accessory', 'Shelf B3', 'bottle.jpg', '2025-09-03', 3),
('Laptop', 'Dell Inspiron with stickers', 'Electronics', 'Locker 5', 'laptop.jpg', '2025-09-04', 1),
('Wallet', 'Brown leather wallet with ID', 'Personal Item', 'Drawer 1', 'wallet.jpg', '2025-09-05', 4);
SELECT * FROM Item;

INSERT INTO Found_Record (Person_ID, FoundDate, Claim_Duration, Item_ID) VALUES
(2, '2025-09-01', 30, 1),
(1, '2025-09-02', 15, 2),
(3, '2025-09-03', 20, 3),
(4, '2025-09-04', 25, 4),
(5, '2025-09-05', 10, 5);
SELECT * FROM Found_Record;

INSERT INTO Claim (Item_ID, Date, Status, Handed_To) VALUES
(1, '2025-09-06', 'Approved', 'Alice Johnson'),
(2, '2025-09-07', 'Pending', NULL),
(3, '2025-09-08', 'Rejected', NULL),
(4, '2025-09-09', 'Approved', 'Diana Clark'),
(5, '2025-09-10', 'Pending', NULL);
SELECT * FROM claim;

INSERT INTO LostFoundDept (Dept_Name, Office_Location, Contact) VALUES
('Campus Lost & Found', 'Main Building Room 101', '555-1001'),
('Student Center L&F', 'Student Center Room 210', '555-1002'),
('Library Desk L&F', 'Library Ground Floor', '555-1003'),
('Gym L&F', 'Gym Reception', '555-1004'),
('Cafeteria L&F', 'Cafeteria Office', '555-1005');
SELECT * FROM lostfoundDept;

INSERT INTO Report (Report_Date, Found_ID, Dept_ID) VALUES
('2025-09-01', 1, 1),
('2025-09-02', 2, 2),
('2025-09-03', 3, 3),
('2025-09-04', 4, 4),
('2025-09-05', 5, 5);

select * from report;

-- trigger
DELIMITER $$
CREATE TRIGGER auto_approve_claim
AFTER INSERT ON Found_Record
FOR EACH ROW
BEGIN
    UPDATE Claim
    SET Status = 'Approved'
    WHERE Item_ID = NEW.Item_ID AND Status = 'Pending';
END $$
DELIMITER ;
INSERT INTO Item (Name, Description, Category, Stores, Photo, Date_Registered, Location_ID)
VALUES ('Smart Watch', 'Black Apple Watch', 'Electronics', 'Locker 7', 'watch.jpg', '2025-10-01', 3);

INSERT INTO Claim (Item_ID, Date, Status, Handed_To)
VALUES (6, '2025-10-02', 'Pending', NULL);

INSERT INTO Found_Record (Person_ID, FoundDate, Claim_Duration, Item_ID)
VALUES (1, '2025-10-02', 15, 6);

SELECT * FROM Claim;


-- stored procedure
DELIMITER $$
CREATE PROCEDURE Get_Unclaimed_Items()
BEGIN
    SELECT i.Item_ID, i.Name, i.Category, c.Status, l.Location_Name
    FROM Item i
    JOIN Claim c ON i.Item_ID = c.Item_ID
    JOIN Location l ON i.Location_ID = l.Location_ID
    WHERE c.Status = 'Pending';
END $$
DELIMITER ;
CALL Get_Unclaimed_Items();

-- store procedure 2
DELIMITER $$
CREATE PROCEDURE Get_Found_Items_By_DateRange(IN start_date DATE, IN end_date DATE)
BEGIN
    SELECT 
        f.Found_ID,
        i.Name AS Item_Name,
        i.Category,
        f.FoundDate,
        CONCAT(p.FName, ' ', p.LName) AS Found_By,
        l.Location_Name,
        c.Status AS Claim_Status
    FROM Found_Record f
    JOIN Person p ON f.Person_ID = p.Person_ID
    JOIN Item i ON f.Item_ID = i.Item_ID
    JOIN Location l ON i.Location_ID = l.Location_ID
    LEFT JOIN Claim c ON i.Item_ID = c.Item_ID
    WHERE f.FoundDate BETWEEN start_date AND end_date
    ORDER BY f.FoundDate;
END $$
DELIMITER ;
CALL Get_Found_Items_By_DateRange('2025-09-01', '2025-09-03');


-- function 1
DELIMITER $$
CREATE FUNCTION Get_Found_Count(p_id INT)
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE found_count INT;

    SELECT COUNT(*) 
    INTO found_count
    FROM Found_Record
    WHERE Person_ID = p_id;

    RETURN found_count;
END $$
DELIMITER ;

SELECT Get_Found_Count(2) AS Found_Items_By_Bob;

