CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100),
    edad INT
);

INSERT INTO usuarios (nombre, edad)
VALUES
    ('Ana', 25),
    ('Carlos', 31),
    ('Laura', 28);