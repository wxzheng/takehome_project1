#abstract class for creating db models, ideally will save to cache first and then save to DB in a batch
from abc import ABC, abstractmethod
from sqlalchemy.orm import declarative_base, Session
from GameCache import set_object

Base = declarative_base()
#need to define the db
engine = create_engine("sqlite:///grid_game.db", echo=True, future=True)

class DBModel(ABC, Base):
    __abstract__ = True  # prevents SQLAlchemy from creating a table for this base
    
    @abstractmethod
    def Create(params = None):
        """Return created instance, with optional params"""
        pass
    
    @abstractmethod throws exception
    def GetOrFail():
        """Return an instance of the class."""
        pass
    
    @abstractmethod throws exception
    def GetOrCreateFail():
        """Return an instance or create an instance if doesn't exist"""
        pass
    
    @abstractmethod throws exception
    def get_key(self):
        """return a key for the object"""
        pass
    
    @abstractmethod throws exception
    def saveToCache(self, key):
       #save the object changes to cache, need to add logic to save to DB in a batch
       set_object(self, key)
    
    @abstractmethod
    def transact(self, func=None):
        """Run func(self) in a transaction"""
        try:
            session = Session(engine)
            with session.begin():
                if func:
                    func(self)
                self.saveToCache(self.get_key())
            #auto commit at the end of block
        except Exception as e:
            #rollback happens automatically in `with session.begin()`
            raise e