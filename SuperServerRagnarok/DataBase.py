import sqlite3

# Table and column names are internal constants (never user input), so they are
# checked against this list. All values are passed as query parameters, which
# prevents SQL injection.
ALLOWED_COLUMNS = {
    "Computers": {"ComputerID", "IP"},
    "Users": {"UserID", "IP", "Username", "Password", "Name", "Phone",
              "AmountGames", "AmountWins", "AmountLosses"},
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS Computers (
    ComputerID INTEGER NOT NULL PRIMARY KEY,
    IP         TEXT    NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS Users (
    UserID       INTEGER NOT NULL PRIMARY KEY,
    IP           TEXT    NOT NULL,
    Username     TEXT    NOT NULL UNIQUE,
    Password     TEXT    NOT NULL,
    Name         TEXT    NOT NULL,
    Phone        TEXT    NOT NULL UNIQUE,
    AmountGames  INTEGER,
    AmountWins   INTEGER,
    AmountLosses INTEGER
);
"""


def _check(table, *columns):
    if table not in ALLOWED_COLUMNS or not set(columns) <= ALLOWED_COLUMNS[table]:
        raise ValueError("Unknown table or column")


class DataBase:
    def __init__(self, db):
        self.conn = sqlite3.connect(db)
        self.cursor = self.conn.cursor()
        # Create the tables on first run, so the server starts with an empty database.
        self.cursor.executescript(SCHEMA)
        self.conn.commit()

    def get_by_value(self, table, column, value):
        try:
            _check(table, column)
            data = self.cursor.execute(
                "SELECT * FROM %s WHERE %s = ?;" % (table, column), (value,))
            return data.fetchall()
        except Exception:
            return 0

    def update(self, table, column_set, value_set, column, value):
        try:
            _check(table, column_set, column)
            self.cursor.execute(
                "UPDATE %s SET %s = ? WHERE %s = ?;" % (table, column_set, column),
                (value_set, value))
            self.conn.commit()
        except Exception:
            return 0

    def add_computer(self, ip):
        try:
            computer = self.get_by_value("Computers", "IP", ip)
            if not computer:
                computer_id = self.cursor.execute("SELECT MAX(ComputerID) FROM Computers;").fetchone()[0]
                computer_id = 1 if computer_id is None else computer_id + 1
                self.cursor.execute("INSERT INTO Computers (ComputerID, IP) VALUES (?, ?);",
                                    (computer_id, ip))
                self.conn.commit()
                return computer_id
            else:
                return computer[0][0]
        except Exception:
            return 0

    def add_user(self, ip, username, password, name, phone_number):
        try:
            user = self.get_by_value("Users", "Username", username)
            if not user:
                user_id = self.cursor.execute("SELECT MAX(UserID) FROM Users;").fetchone()[0]
                user_id = 1 if user_id is None else user_id + 1
                self.cursor.execute(
                    """INSERT INTO Users (UserID, IP, Username, Password, Name, Phone,
                       AmountGames, AmountWins, AmountLosses) VALUES (?, ?, ?, ?, ?, ?, 0, 0, 0);""",
                    (user_id, ip, username, password, name, phone_number))
                self.conn.commit()
                return user_id
            else:
                return user[0][0]
        except Exception:
            return 0

    def user_login(self, username, password, ip):
        try:
            data = self.cursor.execute(
                "SELECT * FROM Users WHERE Username = ? AND Password = ?;",
                (username, password)).fetchall()
            if data:
                user_id = data[0][0]
                self.update("Users", "IP", ip, "UserID", user_id)
                return user_id
            else:
                return 0
        except Exception:
            return 0

    def _increment(self, user_id, column, index):
        try:
            data = self.get_by_value("Users", "UserID", user_id)
            if data:
                amount = int(data[0][index]) + 1
                self.update("Users", column, amount, "UserID", user_id)
                return amount
            else:
                return 0
        except Exception:
            return 0

    def update_number_games(self, user_id):
        return self._increment(user_id, "AmountGames", 6)

    def update_number_wins(self, user_id):
        return self._increment(user_id, "AmountWins", 7)

    def update_number_losses(self, user_id):
        return self._increment(user_id, "AmountLosses", 8)
