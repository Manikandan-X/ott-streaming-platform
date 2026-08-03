from datetime import datetime
from decimal import Decimal

from app.constants.enums import PaymentMethod
from app.constants.enums import PaymentStatus
from app.schemas.base_schema import BaseSchema


class PaymentCreateRequest(BaseSchema):

    payment_method: PaymentMethod

    simulate_failure: bool = False


class PaymentResponse(BaseSchema):

    id: int
    transaction_id: str

    amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal

    payment_method: PaymentMethod
    status: PaymentStatus

    paid_at: datetime


class PaymentHistoryResponse(BaseSchema):

    id: int

    transaction_id: str

    plan_name: str

    amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal

    payment_method: PaymentMethod
    status: PaymentStatus

    paid_at: datetime
    
class PaymentDetailResponse(BaseSchema):

    id: int

    transaction_id: str

    amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal

    payment_method: PaymentMethod
    status: PaymentStatus

    paid_at: datetime
    
class AdminPaymentResponse(BaseSchema):

    id: int

    transaction_id: str

    user_name: str
    plan_name: str

    amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal

    payment_method: PaymentMethod
    status: PaymentStatus

    paid_at: datetime