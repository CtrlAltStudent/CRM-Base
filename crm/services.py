from django.db import connection


def convert_lead_to_opportunity(lead_id: int, employee_id: int) -> None:
    with connection.cursor() as cursor:
        cursor.execute("CALL sp_convert_lead_to_opportunity(%s, %s);", [lead_id, employee_id])


def create_sales_order_from_offer(offer_id: int) -> None:
    with connection.cursor() as cursor:
        cursor.execute("CALL sp_create_sales_order_from_offer(%s);", [offer_id])
