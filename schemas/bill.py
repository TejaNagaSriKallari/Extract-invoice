from pydantic import BaseModel
from typing import List, Optional, Union

class BillItem(BaseModel):
    item_name: str
    item_quantity: Optional[float] = None
    item_rate: Optional[float] = None
    item_amount: Optional[float] = None

class PageLineItems(BaseModel):
    page_no: str
    page_type: str  # Bill Detail | Final Bill | Pharmacy
    bill_items: List[BillItem]

class BillResponseData(BaseModel):
    pagewise_line_items: List[PageLineItems]
    total_item_count: int
    reconciled_amount: Optional[float] = None

class BillResponse(BaseModel):
    is_success: bool
    token_usage: dict
    data: BillResponseData
