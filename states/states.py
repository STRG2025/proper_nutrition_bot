from aiogram.fsm.state import StatesGroup, State

class NutritionStates(StatesGroup):
    WAITING_FOOD_INPUT = State()  
    CONFIRM_FOOD_ENTRY = State()  

class ProfileEditing(StatesGroup):
    CONFIRMATION= State()       
    EDITING= State()    
      
    
class UserDataState(StatesGroup):
    GET_GENDER = State()         
    GET_AGE = State()           
    GET_WEIGHT = State()         
    GET_HEIGHT = State()         
    GET_GOAL = State()           
    GET_ACTIVITY = State()       
