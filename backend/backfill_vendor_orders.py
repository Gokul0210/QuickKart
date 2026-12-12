
from collections import defaultdict

from app import create_app
from models import (
    db,
    OrderItem,
    VendorOrder,
    Commission,
    Settlement,
)
from datetime import datetime, timezone


def get_vendor_order_status(items):
    statuses = {item.vendor_status for item in items}

    if statuses == {"cancelled"}:
        return "cancelled"
    if statuses == {"delivered"}:
        return "delivered"
    if statuses.issubset({"shipped", "delivered"}):
        return "shipped" if "shipped" in statuses else "delivered"
    if statuses == {"pending"}:
        return "pending"

    return "processing"


def backfill_vendor_orders():
    app = create_app()

    with app.app_context():
        try:
            order_items = OrderItem.query.order_by(
                OrderItem.order_id,
                OrderItem.vendor_id
            ).all()

            grouped_items = defaultdict(list)

            for item in order_items:
                grouped_items[
                    (item.order_id, item.vendor_id)
                ].append(item)

            created_orders = 0
            created_commissions = 0
            created_settlements = 0

            for (order_id, vendor_id), items in grouped_items.items():

                vendor_order = VendorOrder.query.filter_by(
                    order_id=order_id,
                    vendor_id=vendor_id
                ).first()

                active_items = [
                    item for item in items
                    if item.vendor_status != "cancelled"
                ]

                total_amount = round(
                    sum(item.subtotal for item in active_items), 2
                )

                status = get_vendor_order_status(items)

                if not vendor_order:
                    vendor_order = VendorOrder(
                        order_id=order_id,
                        vendor_id=vendor_id,
                        total_amount=total_amount,
                        status=status
                    )
                    db.session.add(vendor_order)
                    db.session.flush()
                    created_orders += 1
                else:
                    vendor_order.total_amount = total_amount
                    vendor_order.status = status

                commission = Commission.query.filter_by(
                    vendor_order_id=vendor_order.id
                ).first()

                commission_amount = round(total_amount * 0.10, 2)
                vendor_amount = round(
                    total_amount - commission_amount, 2
                )

                if not commission:
                    commission = Commission(
                        vendor_order_id=vendor_order.id,
                        order_amount=total_amount,
                        commission_rate=10.0,
                        commission_amount=commission_amount,
                        vendor_amount=vendor_amount
                    )
                    db.session.add(commission)
                    created_commissions += 1
                else:
                    commission.order_amount = total_amount
                    commission.commission_amount = commission_amount
                    commission.vendor_amount = vendor_amount

                settlement = Settlement.query.filter_by(
                    vendor_order_id=vendor_order.id
                ).first()

                if not settlement:
                    settlement = Settlement(
                        vendor_order_id=vendor_order.id,
                        vendor_id=vendor_id,
                        amount=vendor_amount,
                        status="cancelled" if status == "cancelled" else "pending",
                        payment_method="demo"
                    )
                    db.session.add(settlement)
                    created_settlements += 1
                else:
                    settlement.amount = vendor_amount
                    if status == "cancelled" and settlement.status == "pending":
                        settlement.status = "cancelled"

            db.session.commit()

            print("Vendor order backfill completed!")
            print("Vendor orders created:", created_orders)
            print("Commissions created:", created_commissions)
            print("Settlements created:", created_settlements)
            print("Vendor groups processed:", len(grouped_items))

        except Exception:
            db.session.rollback()
            raise


if __name__ == "__main__":
    backfill_vendor_orders()
