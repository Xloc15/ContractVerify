"""Toàn bộ enum dùng giữa các module (Data_Contracts §1).

Giá trị enum là `snake_case` tiếng Anh, trùng với JSON. Thêm hoặc đổi giá trị phải qua PR
có người kia duyệt, và sửa cùng lúc `ContractVerify_Data_Contracts.md` §1.
"""

from enum import StrEnum

# ── §1.1 Trạng thái và nguồn dữ liệu ──


class FieldStatus(StrEnum):
    FOUND = "found"
    NOT_STATED = "not_stated"
    UNREADABLE = "unreadable"
    AMBIGUOUS = "ambiguous"


class ValueSource(StrEnum):
    EXTRACTED = "extracted"
    USER_EDITED = "user_edited"
    DERIVED = "derived"


class TriState(StrEnum):
    YES = "yes"
    NO = "no"
    UNCLEAR = "unclear"


class MissingReason(StrEnum):
    NOT_STATED = "not_stated"
    UNREADABLE = "unreadable"
    AMBIGUOUS = "ambiguous"


class InconsistencyType(StrEnum):
    WORDS_VS_DIGITS = "words_vs_digits"
    STATED_VS_RECEIVED = "stated_vs_received"
    TERM_VS_SCHEDULE = "term_vs_schedule"
    SCHEDULE_SUM_MISMATCH = "schedule_sum_mismatch"
    FEE_BUNDLED_IN_SCHEDULE = "fee_bundled_in_schedule"
    OTHER = "other"


class UnaccountedAction(StrEnum):
    IGNORE = "ignore"
    ADD_AS_MONEY_ITEM = "add_as_money_item"
    PART_OF_FIELD = "part_of_field"


# ── §1.2 Tiền, lãi, lịch trả ──


class PeriodUnit(StrEnum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    YEAR = "year"


class InterestKind(StrEnum):
    RATE = "rate"
    AMOUNT_PER_UNIT = "amount_per_unit"
    LUMP_SUM = "lump_sum"
    NONE = "none"


class InterestMethod(StrEnum):
    ON_INITIAL = "on_initial"
    ON_OUTSTANDING = "on_outstanding"
    COMPOUND = "compound"
    UNKNOWN = "unknown"


class AmountBase(StrEnum):
    PRINCIPAL_STATED = "principal_stated"
    AMOUNT_RECEIVED = "amount_received"
    OUTSTANDING = "outstanding"
    OVERDUE_AMOUNT = "overdue_amount"
    UNKNOWN = "unknown"


class PrincipalRepayment(StrEnum):
    AT_MATURITY = "at_maturity"
    INSTALLMENTS = "installments"
    UNKNOWN = "unknown"


class PenaltyKind(StrEnum):
    RATE = "rate"
    FIXED_AMOUNT = "fixed_amount"


class PrepaymentFeeKind(StrEnum):
    UNKNOWN = "unknown"
    NONE = "none"
    RATE = "rate"
    FIXED_AMOUNT = "fixed_amount"


class MoneyTiming(StrEnum):
    AT_DISBURSEMENT = "at_disbursement"
    PERIODIC = "periodic"
    AT_MATURITY = "at_maturity"
    ON_EVENT = "on_event"


class MoneyAmountKind(StrEnum):
    FIXED = "fixed"
    PERCENT_OF_BASE = "percent_of_base"


class MoneyNature(StrEnum):
    """Chỉ là gợi ý của LLM, không ảnh hưởng tính toán."""

    DISGUISED_INTEREST = "disguised_interest"
    COLLATERAL_DEPOSIT = "collateral_deposit"
    THIRD_PARTY_FEE = "third_party_fee"
    SERVICE_FEE = "service_fee"
    UNKNOWN = "unknown"


class CashFlowKind(StrEnum):
    DISBURSEMENT = "disbursement"
    REPAYMENT = "repayment"
    FEE = "fee"


class CalcStatus(StrEnum):
    OK = "ok"
    INSUFFICIENT_DATA = "insufficient_data"
    ERROR = "error"


# `AssumptionCode` là danh sách MỞ (Data_Contracts §1.2): kiểu trong contract là `str`,
# mỗi mã phải có câu trong knowledge/templates (platform/knowledge kiểm lúc khởi động).
# Các hằng dưới đây là những mã đã biết, để code khỏi gõ sai chính tả.
class KnownAssumption:
    REFUNDABLE_UNCLEAR_COUNTED = "REFUNDABLE_UNCLEAR_COUNTED"
    THIRD_PARTY_FEE_UNCERTAIN = "THIRD_PARTY_FEE_UNCERTAIN"
    DISBURSEMENT_DATE_USER_INPUT = "DISBURSEMENT_DATE_USER_INPUT"
    SCHEDULE_DERIVED_FROM_RULE = "SCHEDULE_DERIVED_FROM_RULE"
    PAYMENT_ALLOCATION_COST_FIRST = "PAYMENT_ALLOCATION_COST_FIRST"


# ── §1.3 Các bên, tài liệu, phân loại ──


class Party(StrEnum):
    BORROWER = "borrower"
    LENDER = "lender"
    THIRD_PARTY = "third_party"
    UNKNOWN = "unknown"


class LenderKind(StrEnum):
    INDIVIDUAL = "individual"
    PAWN_SHOP = "pawn_shop"
    APP_LENDER = "app_lender"
    CREDIT_INSTITUTION = "credit_institution"
    UNKNOWN = "unknown"


class DocumentKind(StrEnum):
    LOAN_CONTRACT = "loan_contract"
    NOT_A_LOAN = "not_a_loan"
    UNCLEAR = "unclear"


class ClauseKind(StrEnum):
    PREAMBLE = "preamble"
    ARTICLE = "article"
    SIGNATURE_AREA = "signature_area"
    NOTE = "note"


class SignatureBlock(StrEnum):
    """Có ô ký hay không, KHÔNG phải đã ký chưa."""

    PRESENT = "present"
    ABSENT = "absent"
    UNCLEAR = "unclear"


class SignalCode(StrEnum):
    CREDIT_INSTITUTION_NAME = "credit_institution_name"
    CREDIT_LICENSE = "credit_license"
    PAWN_BUSINESS = "pawn_business"
    BUSINESS_REGISTRATION = "business_registration"
    APP_PLATFORM = "app_platform"
    FOREIGN_CURRENCY_OR_GOLD = "foreign_currency_or_gold"


class Scope(StrEnum):
    IN_SCOPE = "in_scope"
    OUT_OF_SCOPE = "out_of_scope"
    NEEDS_VERIFICATION = "needs_verification"


class RuleSet(StrEnum):
    """Trùng giá trị `pham_vi` trong `legal_chunks.jsonl`."""

    CIVIL_LOAN = "civil_loan"


# ── §1.4 Finding và kết luận ──


class FindingType(StrEnum):
    LEGAL_RISK = "legal_risk"
    UNFAVORABLE = "unfavorable"
    FRAUD_SIGNAL = "fraud_signal"
    INSUFFICIENT_BASIS = "insufficient_basis"


class FindingSource(StrEnum):
    RULE_ENGINE = "rule_engine"
    CLAUSE_ANALYSIS = "clause_analysis"


class Severity(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Action(StrEnum):
    DO_NOT_SIGN = "do_not_sign"
    ASK_LENDER = "ask_lender"
    CONSULT_ADVISOR = "consult_advisor"
    RECAPTURE_PHOTO = "recapture_photo"
    NONE = "none"


class RateZone(StrEnum):
    WITHIN_CAP = "within_cap"
    NEAR_CAP_BELOW = "near_cap_below"
    NEAR_CAP_ABOVE = "near_cap_above"
    ABOVE_CAP = "above_cap"
    NEAR_CRIMINAL = "near_criminal"
    CRIMINAL_LEVEL = "criminal_level"
    UNKNOWN = "unknown"


class Verdict(StrEnum):
    SAFE = "safe"
    CAUTION = "caution"
    HIGH_RISK = "high_risk"
    INSUFFICIENT = "insufficient"


class BranchStatus(StrEnum):
    OK = "ok"
    ERROR = "error"
    TIMEOUT = "timeout"
    SKIPPED = "skipped"


class ValidationErrorCode(StrEnum):
    """Enum `ValidationError` ở Data_Contracts §1.4.

    Đổi tên trong Python để không trùng `pydantic.ValidationError`; giá trị JSON giữ nguyên.
    """

    TRAP_NOT_FOUND = "trap_not_found"
    TRAP_NOT_APPLICABLE = "trap_not_applicable"
    TRAP_MAX_TYPE_EXCEEDED = "trap_max_type_exceeded"
    CLAUSE_NOT_FOUND = "clause_not_found"
    QUOTE_NOT_SUBSTRING = "quote_not_substring"
    NEGATION_CHANGED = "negation_changed"
    CHUNK_NOT_FOUND = "chunk_not_found"
    RULE_NOT_VERIFIED = "rule_not_verified"
    SCOPE_NEEDS_VERIFICATION = "scope_needs_verification"
    CONFLICT_WITH_CALC = "conflict_with_calc"
