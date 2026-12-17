"""Phase 4 Connected Small-Business ERP: Inventory, Parties, Transactional Sales/Purchases, Payroll & Assets."""

from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import ErpAsset, ErpEmployee, ErpParty, ErpProduct, ErpTransaction, User
from app.security.auth import log_audit_event


def record_erp_transaction(
    db: Session,
    user: User,
    tx_type: str,
    product_id: Optional[int],
    party_id: Optional[int],
    quantity: float,
    unit_price_inr: float,
    tax_percent: float = 0.0,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Atomically record SALE / PURCHASE / EXPENSE / REVERSAL updating product stock and party balance inside one DB transaction."""
    if quantity <= 0 or unit_price_inr < 0 or tax_percent < 0:
        raise ValueError("Quantity must be positive and prices/taxes non-negative.")

    prod = None
    if product_id is not None:
        prod = (
            db.query(ErpProduct)
            .filter(ErpProduct.id == product_id, ErpProduct.user_id == user.id)
            .first()
        )
        if not prod:
            raise ValueError("Referenced product not found for your workspace.")

    party = None
    if party_id is not None:
        party = (
            db.query(ErpParty)
            .filter(ErpParty.id == party_id, ErpParty.user_id == user.id)
            .first()
        )
        if not party:
            raise ValueError("Referenced party not found for your workspace.")

    subtotal = round(quantity * unit_price_inr, 2)
    total = round(subtotal * (1.0 + tax_percent / 100.0), 2)

    if (
        party
        and tx_type in {"SALE", "PURCHASE"}
        and party.party_type != ("CUSTOMER" if tx_type == "SALE" else "SUPPLIER")
    ):
        raise ValueError("Party type does not match transaction")
    if prod and tx_type in {"SALE", "PURCHASE", "REVERSAL"}:
        if tx_type == "SALE" and prod.quantity < quantity:
            raise ValueError(
                f"Insufficient stock for {prod.name}: available {prod.quantity}, requested {quantity}"
            )
        delta = -quantity if tx_type == "SALE" else quantity
        # Compare and update the observed stock in one statement on SQLite and PostgreSQL.
        changed = (
            db.query(ErpProduct)
            .filter(
                ErpProduct.id == prod.id,
                ErpProduct.user_id == user.id,
                ErpProduct.quantity == prod.quantity,
            )
            .update(
                {"quantity": round(prod.quantity + delta, 3)}, synchronize_session=False
            )
        )
        if not changed:
            db.rollback()
            raise ValueError("Stock changed. Refresh before recording the transaction.")
        db.refresh(prod)

    if party and tx_type in {"SALE", "PURCHASE", "REVERSAL"}:
        new_balance = (
            max(0.0, party.balance_inr - total)
            if tx_type == "REVERSAL"
            else party.balance_inr + total
        )
        changed = (
            db.query(ErpParty)
            .filter(
                ErpParty.id == party.id,
                ErpParty.user_id == user.id,
                ErpParty.balance_inr == party.balance_inr,
            )
            .update({"balance_inr": round(new_balance, 2)}, synchronize_session=False)
        )
        if not changed:
            db.rollback()
            raise ValueError("Party balance changed. Refresh and try again.")
        db.refresh(party)

    tx = ErpTransaction(
        user_id=user.id,
        tx_type=tx_type,
        product_id=prod.id if prod else None,
        party_id=party.id if party else None,
        quantity=quantity,
        unit_price_inr=unit_price_inr,
        tax_percent=tax_percent,
        total_inr=total,
        notes=notes,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    log_audit_event(
        db,
        f"erp_{tx_type.lower()}",
        "erp_transaction",
        user_id=user.id,
        resource_id=str(tx.id),
    )
    return {
        "id": tx.id,
        "tx_type": tx.tx_type,
        "total_inr": tx.total_inr,
        "updated_stock": prod.quantity if prod else None,
    }


def compute_asset_depreciation(asset: ErpAsset) -> Dict[str, Any]:
    """Deterministic Straight-Line (SLM) and indicative Written-Down Value (WDV) depreciation schedule."""
    cost = asset.purchase_cost_inr
    residual = min(cost, max(0.0, asset.residual_value_inr))
    life = max(1, asset.useful_life_years)
    if asset.depreciation_method == "WDV":
        rate = 1.0 - ((max(1.0, residual) / max(1.0, cost)) ** (1.0 / life))
        annual = round(cost * rate, 2)
    else:
        annual = round((cost - residual) / life, 2)
    return {
        "id": asset.id,
        "asset_name": asset.asset_name,
        "method": asset.depreciation_method,
        "purchase_cost_inr": cost,
        "annual_depreciation_estimate_inr": annual,
        "first_year_book_value_inr": round(max(residual, cost - annual), 2),
        "note": "User-selected accounting depreciation math; statutory IT/Companies Act blocks must be verified with your CA.",
    }


def get_erp_dashboard_summary(db: Session, user: User) -> Dict[str, Any]:
    products = db.query(ErpProduct).filter(ErpProduct.user_id == user.id).all()
    parties = db.query(ErpParty).filter(ErpParty.user_id == user.id).all()
    txs = (
        db.query(ErpTransaction)
        .filter(ErpTransaction.user_id == user.id)
        .order_by(ErpTransaction.id.desc())
        .all()
    )
    employees = db.query(ErpEmployee).filter(ErpEmployee.user_id == user.id).all()
    assets = db.query(ErpAsset).filter(ErpAsset.user_id == user.id).all()

    total_sales = round(sum(t.total_inr for t in txs if t.tx_type == "SALE"), 2)
    total_purchases = round(sum(t.total_inr for t in txs if t.tx_type == "PURCHASE"), 2)
    total_expenses = round(sum(t.total_inr for t in txs if t.tx_type == "EXPENSE"), 2)
    inventory_value = round(sum(p.quantity * p.purchase_price_inr for p in products), 2)
    low_stock = [p.name for p in products if p.quantity <= p.reorder_threshold]
    monthly_payroll = round(
        sum(
            (e.monthly_salary_inr * min(30, e.attendance_days) / 26.0)
            for e in employees
        ),
        2,
    )

    return {
        "kpis": {
            "total_sales_inr": total_sales,
            "total_purchases_inr": total_purchases,
            "total_expenses_inr": total_expenses,
            "inventory_valuation_inr": inventory_value,
            "low_stock_alerts": low_stock,
            "estimated_monthly_payroll_inr": monthly_payroll,
            "assets_count": len(assets),
        },
        "products": [
            {
                "id": p.id,
                "sku": p.sku,
                "name": p.name,
                "category": p.category,
                "quantity": p.quantity,
                "purchase_price_inr": p.purchase_price_inr,
                "selling_price_inr": p.selling_price_inr,
                "reorder_threshold": p.reorder_threshold,
                "supplier_name": p.supplier_name,
            }
            for p in products
        ],
        "parties": [
            {
                "id": pr.id,
                "party_type": pr.party_type,
                "name": pr.name,
                "balance_inr": pr.balance_inr,
            }
            for pr in parties
        ],
        "transactions": [
            {
                "id": t.id,
                "tx_type": t.tx_type,
                "quantity": t.quantity,
                "unit_price_inr": t.unit_price_inr,
                "total_inr": t.total_inr,
                "notes": t.notes,
                "created_at": t.created_at.isoformat(),
            }
            for t in txs[:30]
        ],
        "employees": [
            {
                "id": e.id,
                "name": e.name,
                "role_title": e.role_title,
                "monthly_salary_inr": e.monthly_salary_inr,
                "attendance_days": e.attendance_days,
                "leave_days": e.leave_days,
            }
            for e in employees
        ],
        "assets": [compute_asset_depreciation(a) for a in assets],
    }
