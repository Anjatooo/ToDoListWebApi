from uuid import UUID


NIL_UUID = UUID(int=0)


def check_str(value : str) -> str:
        if value is None:
            raise ValueError(f"There is no value in the variable: {type(value)}")

        if not isinstance(value, str):
               raise TypeError(f"Expected str, got {type(value).__name__}")

        if not value.strip():
                 raise ValueError(f"String cannot be empty - {type(value).__name__}")
       
        
        return value

def check_uuid(value : UUID) -> UUID:


      if value is None:
             raise ValueError("UUID cannot be None")

      if not isinstance(value, UUID):
               raise TypeError(f"Expected UUID, got {type(value).__name__}")
                           
      if value == NIL_UUID:
              raise ValueError(f"UUID cannot be empty or null")
                  
      return value

        
      
      
        

        

      

     
      
        