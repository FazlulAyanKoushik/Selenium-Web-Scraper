from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from .database import Base

class ScrapeJob(Base):
    __tablename__ = "scrape_jobs"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_name = Column(String, index=True)
    status = Column(String) # pending, completed, failed
    data = Column(Text, nullable=True) # JSON string of menu
    created_at = Column(DateTime, default=datetime.utcnow)
