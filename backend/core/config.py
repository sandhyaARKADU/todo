## Import os to read environment variables.
import os

## Import load_dotenv to read values from the .env file.
from dotenv import load_dotenv

## Import URL to safely build the database connection URL.
from sqlalchemy.engine import URL


## Load environment variables from the .env file.
load_dotenv()


## Read the MySQL server address or use the local default.
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")

## Read the MySQL server port or use MySQL's default port.
DB_PORT = int(os.getenv("DB_PORT", "3306"))

## Read the MySQL account name or use the local default.
DB_USER = os.getenv("DB_USER", "root")

## Read the MySQL password without placing it in this source file.
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

## Read the database name or use the To-Do database name.
DB_NAME = os.getenv("DB_NAME", "todo_db")


## Build SQLAlchemy's MySQL connection URL from the environment settings.
DATABASE_URL = URL.create(

    ## Select the MySQL driver that uses the PyMySQL package.
    drivername="mysql+pymysql",

    ## Set the database username.
    username=DB_USER,

    ## Set the database password.
    password=DB_PASSWORD,

    ## Set the database server address.
    host=DB_HOST,

    ## Set the MySQL port number.
    port=DB_PORT,

    ## Set the target database name.
    database=DB_NAME,
)
