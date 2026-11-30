from src.entities.abstract.base_entity  import BaseEntity
from src.entities.strategy import strategies

class User(BaseEntity):

    def __init__(self, *, first_name : str, last_name : str, login : str, password_hash : str):
        super().__init__()
        self.first_name = first_name
        self.last_name = last_name
        self.login = login
        self._password_hash = password_hash

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value : str) -> None:
        self._first_name = strategies.check_str(value)

    @property
    def last_name(self) -> str:
        return self._last_name
        
    @last_name.setter
    def first_name(self, value : str) -> None:
        self._last_name = strategies.check_str(value)
      
    @property
    def login(self) -> str:
       return self._login
           
    @login.setter
    def login(self, value : str) -> None:
        self._login = strategies.check_str(value)





