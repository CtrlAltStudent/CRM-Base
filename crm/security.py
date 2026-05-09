from dataclasses import dataclass


FULL_ACCESS_ROLES = {"Admin", "Sales Manager", "Finance"}
MASKED_ROLES = {"Sales Rep", "Back Office"}


@dataclass
class SecurityContext:
    role: str
    region: str
    employee_id: int


def can_access_contractor(ctx: SecurityContext, owner_employee_id: int, contractor_region: str) -> bool:
    if ctx.role in FULL_ACCESS_ROLES:
        return True
    if ctx.role == "Sales Rep":
        return ctx.employee_id == owner_employee_id
    return ctx.region == contractor_region


def mask_contact_value(value: str, role: str) -> str:
    if role not in MASKED_ROLES:
        return value
    if "@" in value:
        name, domain = value.split("@", maxsplit=1)
        if len(name) <= 2:
            return f"**@{domain}"
        return f"{name[:2]}***@{domain}"
    if len(value) <= 4:
        return "*" * len(value)
    return f"{value[:2]}***{value[-2:]}"
