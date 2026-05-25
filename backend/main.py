from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI()

# Allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DB setup
engine = create_engine("sqlite:///./messages.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# DB Model
class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String)
    subject = Column(String)
    message = Column(String)

Base.metadata.create_all(bind=engine)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Request schema
class MessageSchema(BaseModel):
    name: str
    email: str
    subject: str
    message: str

# POST
@app.post("/contact")
def save_message(data: MessageSchema, db: Session = Depends(get_db)):
    new_msg = Message(**data.dict())
    db.add(new_msg)
    db.commit()
    db.refresh(new_msg)
    return {"msg": "Message saved successfully"}

# GET
@app.get("/messages")
def get_messages(db: Session = Depends(get_db)):
    return db.query(Message).all()

# Home
@app.get("/")
def home():
    return {"message": "Backend is running"}