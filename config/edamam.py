from environs import Env

env = Env()
env.read_env()

edamam_api_key = env('EDAMAM_API_KEY')
edamam_api_id = env('EDAMAM_API_ID')
edamam_api_url = env('EDAMAM_API_URL')
