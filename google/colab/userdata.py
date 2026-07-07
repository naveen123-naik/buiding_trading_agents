import os

def get(key, default=None):
    """
    Mock implementation of google.colab.userdata.get for local environment.
    Redirects to standard OS environment variables.
    """
    return os.environ.get(key, default)
