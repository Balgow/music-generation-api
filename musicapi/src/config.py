from environs import Env

env = Env()
env.read_env()

MUSIC_API_KEY = env("MUSIC_API_KEY", default="")
MUSIC_API_URL = 'https://api.musicapi.ai/api/v1'
UUID_TEST_CHECK = env("UUID_TEST_CHECK", default="test-uuid")