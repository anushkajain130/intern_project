# 16/12/2025 AAT review by APN

from sqlmodel import SQLModel, Field, Index


class IDAllocation(SQLModel, table=True):

    __tablename__ = "id_allocations"
    
    id: str = Field(primary_key=True, index=True)
    type: str = Field(index=True)
    allocated: bool = Field(default=False, index=True)
    
    __table_args__ = (
        # Composite index for fast unallocated ID lookup
        Index('idx_type_allocated', 'type', 'allocated'),
    )