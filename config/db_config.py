from environs import Env

env = Env()
env.read_env()

DB_CONFIG = {
    'host': env('DB_HOST'),
    'user': env('DB_USER'),
    'password': env('DB_PASSWORD'),
    'db': env('DB_NAME'),  
    'port': env.int('DB_PORT'), 
    'minsize': 1,  
    'maxsize': 10,
    'autocommit': True
}