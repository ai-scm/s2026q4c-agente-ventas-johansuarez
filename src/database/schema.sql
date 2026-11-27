CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY,
    vendedor TEXT NOT NULL,
    sede TEXT NOT NULL,
    producto TEXT NOT NULL,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio INTEGER NOT NULL CHECK (precio > 0),
    fecha TEXT NOT NULL
);