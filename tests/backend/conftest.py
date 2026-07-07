import os

# Force LLM_PROVIDER to mock for all tests to avoid hitting real APIs
# and failing when the local .env has a real key but the environment lacks proxy libs (e.g. socksio)
os.environ["LLM_PROVIDER"] = "mock"
os.environ["AUTO_CREATE_TABLES"] = "true"
