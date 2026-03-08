"""
AgriHelper  ·  Farmer routes
  - Profile management
  - Expense CRUD
  - Expected returns upsert
  - Financial summary & suggestions
  - Buyer listings discovery
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import require_role, get_current_user
from backend.models.user import User
from backend.models.domain import (
    FarmerProfile, Expense, ExpenseCategory, ExpectedReturn, BuyerListing
)
from backend.schemas.schemas import (
    FarmerProfileOut, FarmerProfileUpdate,
    ExpenseCreate, ExpenseOut,
    ExpectedReturnUpsert, FinancialSummary,
    BuyerListingOut,
)

router = APIRouter()
_farmer_access = require_role("farmer", "premium_farmer")


# ─── Profile ────────────────────────────────────────────────────────────
@router.get("/profile", response_model=FarmerProfileOut)
def get_profile(
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    return profile


@router.patch("/profile", response_model=FarmerProfileOut)
def update_profile(
    payload: FarmerProfileUpdate,
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


# ─── Expense Categories ──────────────────────────────────────────────────
@router.get("/expense-categories")
def get_categories(db: Session = Depends(get_db), _=Depends(_farmer_access)):
    cats = db.query(ExpenseCategory).all()
    return [{"id": c.id, "name": c.name} for c in cats]


# ─── Expenses ────────────────────────────────────────────────────────────
@router.get("/expenses", response_model=List[ExpenseOut])
def list_expenses(
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    expenses = (
        db.query(Expense)
        .filter(Expense.farmer_id == current_user.id)
        .order_by(Expense.purchase_date.desc())
        .all()
    )
    result = []
    for e in expenses:
        result.append(ExpenseOut(
            id=e.id,
            category_id=e.category_id,
            category_name=e.category.name,
            item_name=e.item_name,
            quantity=float(e.quantity) if e.quantity else None,
            unit=e.unit,
            unit_price=float(e.unit_price),
            total_amount=e.total_amount,
            purchase_date=e.purchase_date,
            notes=e.notes,
            created_at=e.created_at,
        ))
    return result


@router.post("/expenses", response_model=ExpenseOut, status_code=201)
def add_expense(
    payload: ExpenseCreate,
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    cat = db.query(ExpenseCategory).filter(ExpenseCategory.id == payload.category_id).first()
    if not cat:
        raise HTTPException(status_code=400, detail="Invalid category_id")
    expense = Expense(
        farmer_id=current_user.id,
        **payload.model_dump()
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return ExpenseOut(
        id=expense.id,
        category_id=expense.category_id,
        category_name=expense.category.name,
        item_name=expense.item_name,
        quantity=float(expense.quantity) if expense.quantity else None,
        unit=expense.unit,
        unit_price=float(expense.unit_price),
        total_amount=expense.total_amount,
        purchase_date=expense.purchase_date,
        notes=expense.notes,
        created_at=expense.created_at,
    )


@router.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(
    expense_id: int,
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.farmer_id == current_user.id,
    ).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()


# ─── Expected Returns ────────────────────────────────────────────────────
@router.put("/returns")
def upsert_returns(
    payload: ExpectedReturnUpsert,
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    record = db.query(ExpectedReturn).filter(ExpectedReturn.farmer_id == current_user.id).first()
    if record:
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(record, k, v)
    else:
        record = ExpectedReturn(farmer_id=current_user.id, **payload.model_dump())
        db.add(record)
    db.commit()
    db.refresh(record)
    return record


# ─── Financial Summary ───────────────────────────────────────────────────
@router.get("/financial-summary", response_model=FinancialSummary)
def financial_summary(
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    expenses = db.query(Expense).filter(Expense.farmer_id == current_user.id).all()
    total_investment = sum(e.total_amount for e in expenses)

    ret = db.query(ExpectedReturn).filter(ExpectedReturn.farmer_id == current_user.id).first()
    expected_revenue = 0.0
    actual_revenue = 0.0
    if ret:
        if ret.expected_yield_kg and ret.expected_price_per_kg:
            expected_revenue = float(ret.expected_yield_kg) * float(ret.expected_price_per_kg)
        if ret.actual_yield_kg and ret.actual_price_per_kg:
            actual_revenue = float(ret.actual_yield_kg) * float(ret.actual_price_per_kg)

    expected_profit = expected_revenue - total_investment
    actual_profit = actual_revenue - total_investment

    # Plain-language suggestion
    if total_investment == 0:
        suggestion = "No expenses recorded yet. Start adding your input costs to track profitability."
    elif expected_profit > 0:
        roi = (expected_profit / total_investment) * 100
        suggestion = (
            f"You are on track for a ₹{expected_profit:,.0f} profit "
            f"(ROI {roi:.1f}%). "
            "Consider comparing input costs to crop-specific recommendations to optimise spending."
        )
    elif expected_profit < 0:
        suggestion = (
            f"Current projections show a loss of ₹{abs(expected_profit):,.0f}. "
            "Review your fertiliser and pesticide costs — switching to organic alternatives "
            "or bulk purchasing may reduce expenses significantly."
        )
    else:
        suggestion = "You are at break-even. Increasing yield or negotiating better sell prices can improve margins."

    return FinancialSummary(
        total_investment=total_investment,
        expected_revenue=expected_revenue,
        actual_revenue=actual_revenue,
        expected_profit=expected_profit,
        actual_profit=actual_profit,
        suggestion=suggestion,
    )


# ─── Buyer Discovery (for Farmers) ──────────────────────────────────────
@router.get("/buyers", response_model=List[BuyerListingOut])
def discover_buyers(
    current_user: User = Depends(_farmer_access),
    db: Session = Depends(get_db),
):
    """Return all active buyer listings that farmers can view."""
    listings = db.query(BuyerListing).filter(BuyerListing.is_active == True).order_by(BuyerListing.created_at.desc()).all()
    result = []
    for l in listings:
        result.append(BuyerListingOut(
            id=l.id,
            buyer_id=l.buyer_id,
            buyer_name=l.buyer.full_name,
            buyer_email=l.buyer.email,
            buyer_phone=l.buyer.phone,
            crop_name=l.crop_name,
            variety=l.variety,
            quantity_kg=float(l.quantity_kg),
            max_price_per_kg=float(l.max_price_per_kg) if l.max_price_per_kg else None,
            location=l.location,
            quality_notes=l.quality_notes,
            is_active=l.is_active,
            created_at=l.created_at,
        ))
    return result
