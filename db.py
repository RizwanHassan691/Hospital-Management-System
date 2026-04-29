import mysql.connector
from mysql.connector import Error

class Database:
    """Singleton Database connection manager"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance.connection = None
            cls._instance.config = {
                "host": "localhost",
                "user": "root",
                "password": "",
                "database": "hospital_db"
            }
        return cls._instance

    def connect(self, host=None, user=None, password=None, database=None):
        """Establish database connection"""
        if host: self.config['host'] = host
        if user: self.config['user'] = user
        if password is not None: self.config['password'] = password
        if database: self.config['database'] = database

        try:
            self.connection = mysql.connector.connect(
                host=self.config['host'],
                user=self.config['user'],
                password=self.config['password'],
                database=self.config['database']
            )
            return True
        except Error as e:
            print(f"Error connecting to MySQL Database: {e}")
            return False

    def get_connection(self):
        """Get current database connection. Connects with defaults if not connected."""
        if self.connection is None or not self.connection.is_connected():
            self.connect()
        return self.connection

    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def execute_query(self, query, params=None):
        """Execute INSERT, UPDATE, DELETE queries"""
        conn = self.get_connection()
        if not conn:
            return False, "Database connection failed"
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            last_row_id = cursor.lastrowid
            cursor.close()
            return True, last_row_id
        except Error as e:
            return False, str(e)

    def fetch_all(self, query, params=None):
        """Execute SELECT queries returning multiple rows as list of dicts"""
        conn = self.get_connection()
        if not conn:
            return None
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            result = [dict(zip(columns, row)) for row in rows]
            cursor.close()
            return result
        except Error as e:
            print(f"Error executing fetch_all: {e}")
            return None

    def fetch_one(self, query, params=None):
        """Execute SELECT queries returning a single row as dict"""
        conn = self.get_connection()
        if not conn:
            return None
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                result = dict(zip(columns, row))
            else:
                result = None
            cursor.close()
            return result
        except Error as e:
            print(f"Error executing fetch_one: {e}")
            return None