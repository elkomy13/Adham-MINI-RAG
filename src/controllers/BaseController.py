'''
the BaseController file defines a BaseController class, which serves as a parent (base) class for other controllers in your project.

That means all of other controller can inherit common functionality from it — instead of repeating the same code everywhere.
'''

from helpers.config import get_settings, Settings
import os
import random
import string

class BaseController:

    def __init__(self):
        self.app_settings=get_settings()

        # This finds the **root directory** of my project (src/)
        self.base_dir= os.path.dirname(os.path.dirname(__file__))

        # This creates the absolute path to your assets/files/ folder.
        self.files_dir = os.path.join(
            self.base_dir,
            'assets/files'
        )

        self.database_dir = os.path.join(
            self.base_dir,
            'assets/database'
        )

    # This method generates a **random string** (letters + digits) of a given length (default: 12) this used for create unique file names
    def generate_random_string(self,length:int=12):

        return ''.join(random.choices(string.ascii_lowercase + string.digits, k = length))
    

    def get_database_path(self, db_name:str):

        database_path = os.path.join(
            self.database_dir,
            db_name
        )

        if not os.path.exists(database_path):
            os.makedirs(database_path)
            
        return database_path