from sqlalchemy import Column, BigInteger, String, Text, DateTime
from sqlalchemy.sql import func

from database import Base


class Inquiry(Base):

    __tablename__ = "inquiries"

    id = Column(BigInteger, primary_key=True, index=True)

    customer_name = Column(String(150), nullable=False)

    email = Column(String(150), nullable=True)

    phone = Column(String(20), nullable=True)

    message = Column(Text, nullable=False)

    category = Column(
        String(50),
        default="Needs Manual Review"
    )

    urgency = Column(
        String(20),
        default="Medium"
    )

    summary = Column(Text)

    suggested_reply = Column(Text)

    status = Column(
        String(20),
        default="New"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )