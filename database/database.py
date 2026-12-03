from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy_utils import database_exists, create_database
from .local_settings import postgresql as settings

def get_engine(user, password, host, port, db): # function that sets up connection to PostgreSQL and gives
    # SQLAlchemy an engine that backend can use to talk to the database
    url = f"postgresql://{user}:{password}@{host}:{port}/{db}" # creates the connection URL that SQLAlchemy needs

    if not database_exists(url): # checks whether PostgreSQL databse specified by url already exists
        create_database(url)
    engine = create_engine( # creates the SQLAlchemy engine which is how application communicates with PostgreSQL
        url,
        pool_size=10, # maximum number of database connections that will be kept persistently in connection pool
        max_overflow=10, # maximum number of temporary database connections that can be opened beyond pool size
        pool_timeout=30, # maximum number of seconds an application will wait to get a database connection from
        # the connection pool before giving up and throwing an error 
        echo=False, # controls SQLAlchemy's logging, when False SQL statements are not printed to terminal
        pool_pre_ping=True
    )
    return engine 

def get_engine_from_settings():
    keys = ['pguser', 'pgpasswd', 'pghost', 'pgport', 'pgdb']
    if not all(settings.get(key) for key in keys):
        raise ValueError('Bad configuration file')
    return get_engine(settings['pguser'], # calls the function with the values from the settings file 
                    settings ['pgpasswd'],
                    settings ['pghost'],
                    settings ['pgport'],
                    settings['pgdb']
    )

def get_session():
    engine = get_engine_from_settings()
    session = sessionmaker(engine)()
    return session

engine = get_engine_from_settings()
SessionLocal = sessionmaker(bind=engine)

#print(get_engine_from_settings().url)
#print(session)