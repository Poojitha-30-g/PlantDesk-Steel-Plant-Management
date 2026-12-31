from datetime import date
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import (
    GoodsReceipt,
    Material,
    ProductionBatch,
    ProductionConsumption,
    PurchaseOrder,
    QualityInspection,
    StockTransaction,
    Supplier
)

main = Blueprint("main", __name__)


def number_from_form(field_name):
    try:
        value = float(request.form.get(field_name, ""))
        if value <= 0:
            raise ValueError
        return value
    except (TypeError, ValueError):
        raise ValueError(f"Enter a valid positive number for {field_name}.")


@main.route("/")
def dashboard():
    materials = Material.query.order_by(Material.name).all()
    recent_transactions = (
        StockTransaction.query
        .order_by(StockTransaction.transaction_date.desc())
        .limit(8)
        .all()
    )

    total_stock = sum(item.current_stock for item in materials)
    low_stock_count = sum(
        1 for item in materials
        if item.current_stock <= item.minimum_stock
    )

    categories = {}
    for material in materials:
        category = material.category or "Uncategorised"
        categories[category] = categories.get(category, 0) + 1

    movement_summary = []
    for transaction in recent_transactions[:6]:
        movement_summary.append({
            "label": transaction.material.name,
            "type": transaction.transaction_type,
            "quantity": transaction.quantity,
        })

    return render_template(
        "dashboard.html",
        materials=materials,
        recent_transactions=recent_transactions,
        total_stock=total_stock,
        low_stock_count=low_stock_count,
        supplier_count=Supplier.query.count(),
        batch_count=ProductionBatch.query.count(),
        pending_order_count=PurchaseOrder.query.filter_by(status="Pending").count(),
        categories=categories,
        movement_summary=movement_summary,
    )


@main.route("/materials", methods=["GET", "POST"])
def materials():
    if request.method == "POST":
        try:
            material = Material(
                material_code=request.form["material_code"].strip(),
                name=request.form["name"].strip(),
                category=request.form.get("category", "").strip(),
                unit=request.form.get("unit", "tonne").strip(),
                minimum_stock=number_from_form("minimum_stock"),
                current_stock=0
            )
            db.session.add(material)
            db.session.commit()
            flash("Material added successfully.", "success")
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("Material code already exists.", "error")

        return redirect(url_for("main.materials"))

    search_text = request.args.get("q", "").strip()
    stock_filter = request.args.get("status", "all")

    query = Material.query
    if search_text:
        pattern = f"%{search_text}%"
        query = query.filter(
            or_(
                Material.name.ilike(pattern),
                Material.material_code.ilike(pattern),
                Material.category.ilike(pattern),
            )
        )

    materials_list = query.order_by(Material.name).all()
    if stock_filter == "low":
        materials_list = [
            item for item in materials_list
            if item.current_stock <= item.minimum_stock
        ]
    elif stock_filter == "healthy":
        materials_list = [
            item for item in materials_list
            if item.current_stock > item.minimum_stock
        ]

    return render_template(
        "materials.html",
        materials=materials_list,
        search_text=search_text,
        stock_filter=stock_filter,
    )


def material_link_counts(material_id):
    """Return related-record counts before a material can be deleted."""
    purchase_orders = PurchaseOrder.query.filter_by(material_id=material_id).count()
    goods_receipts = (
        GoodsReceipt.query.join(PurchaseOrder)
        .filter(PurchaseOrder.material_id == material_id).count()
    )
    quality_checks = (
        QualityInspection.query.join(GoodsReceipt)
        .join(PurchaseOrder)
        .filter(PurchaseOrder.material_id == material_id).count()
    )
    stock_transactions = StockTransaction.query.filter_by(
        material_id=material_id
    ).count()
    production_records = ProductionConsumption.query.filter_by(
        material_id=material_id
    ).count()

    return {
        "purchase_orders": purchase_orders,
        "goods_receipts": goods_receipts,
        "quality_checks": quality_checks,
        "stock_transactions": stock_transactions,
        "production_records": production_records,
    }


@main.route("/materials/<int:material_id>/edit", methods=["GET", "POST"])
def edit_material(material_id):
    material = db.session.get(Material, material_id)
    if material is None:
        flash("That material could not be found.", "error")
        return redirect(url_for("main.materials"))

    if request.method == "POST":
        try:
            material_code = request.form["material_code"].strip()
            name = request.form["name"].strip()
            category = request.form.get("category", "").strip()
            unit = request.form.get("unit", "tonne").strip()
            minimum_stock = number_from_form("minimum_stock")

            if not material_code or not name or not unit:
                raise ValueError("Material code, name and unit are required.")

            duplicate = Material.query.filter(
                Material.material_code == material_code,
                Material.id != material.id,
            ).first()
            if duplicate:
                raise ValueError("That material code is already in use.")

            material.material_code = material_code
            material.name = name
            material.category = category
            material.unit = unit
            material.minimum_stock = minimum_stock
            db.session.commit()
            flash("Material details updated successfully.", "success")
            return redirect(url_for("main.material_detail", material_id=material.id))
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("That material code is already in use.", "error")

    return render_template("material_edit.html", material=material)


@main.route("/materials/<int:material_id>/delete", methods=["POST"])
def delete_material(material_id):
    material = db.session.get(Material, material_id)
    if material is None:
        flash("That material could not be found.", "error")
        return redirect(url_for("main.materials"))

    counts = material_link_counts(material.id)
    blocking = {
        key: value for key, value in counts.items()
        if key != "stock_transactions" and value > 0
    }
    if blocking:
        labels = {
            "purchase_orders": "purchase order(s)",
            "goods_receipts": "goods receipt(s)",
            "quality_checks": "quality check(s)",
            "production_records": "production consumption record(s)",
        }
        details = ", ".join(
            f"{value} {labels[key]}" for key, value in blocking.items()
        )
        flash(
            f"Delete blocked: {material.name} is linked to {details}. "
            "Keep the material so its operational history remains intact.",
            "error",
        )
        return redirect(url_for("main.material_detail", material_id=material.id))

    if counts["stock_transactions"] and request.form.get("remove_stock_transactions") != "yes":
        flash(
            f"Delete blocked: {material.name} has {counts['stock_transactions']} "
            "stock transaction(s). Confirm removal of those test movements first.",
            "error",
        )
        return redirect(url_for("main.material_detail", material_id=material.id))

    try:
        if counts["stock_transactions"]:
            StockTransaction.query.filter_by(material_id=material.id).delete(
                synchronize_session=False
            )
        material_name = material.name
        db.session.delete(material)
        db.session.commit()
        flash(f"Material {material_name} and its confirmed stock movements were deleted.", "success")
        return redirect(url_for("main.materials"))
    except IntegrityError:
        db.session.rollback()
        flash(
            "Delete blocked because another record references this material. "
            "No data was removed.",
            "error",
        )
        return redirect(url_for("main.material_detail", material_id=material.id))


@main.route("/materials/<int:material_id>")
def material_detail(material_id):
    material = db.session.get(Material, material_id)
    if material is None:
        flash("That material could not be found.", "error")
        return redirect(url_for("main.materials"))

    transactions = (
        StockTransaction.query
        .filter_by(material_id=material.id)
        .order_by(StockTransaction.transaction_date.desc())
        .all()
    )
    return render_template(
        "material_detail.html",
        material=material,
        transactions=transactions,
        link_counts=material_link_counts(material.id),
    )


@main.route("/suppliers", methods=["GET", "POST"])
def suppliers():
    if request.method == "POST":
        supplier = Supplier(
            supplier_code=request.form["supplier_code"].strip(),
            name=request.form["name"].strip(),
            contact_person=request.form.get("contact_person", "").strip(),
            phone=request.form.get("phone", "").strip(),
            email=request.form.get("email", "").strip(),
            address=request.form.get("address", "").strip()
        )

        try:
            db.session.add(supplier)
            db.session.commit()
            flash("Supplier added successfully.", "success")
        except IntegrityError:
            db.session.rollback()
            flash("Supplier code already exists.", "error")

        return redirect(url_for("main.suppliers"))

    return render_template(
        "suppliers.html",
        suppliers=Supplier.query.order_by(Supplier.name).all()
    )


@main.route("/stock", methods=["GET", "POST"])
def stock():
    if request.method == "POST":
        try:
            material = db.session.get(
                Material,
                int(request.form["material_id"])
            )
            quantity = number_from_form("quantity")
            transaction_type = request.form["transaction_type"]

            if material is None:
                raise ValueError("Select a valid material.")

            if transaction_type not in ("IN", "OUT"):
                raise ValueError("Transaction type must be IN or OUT.")

            if transaction_type == "OUT" and quantity > material.current_stock:
                raise ValueError("Issue quantity cannot exceed available stock.")

            if transaction_type == "IN":
                material.current_stock += quantity
            else:
                material.current_stock -= quantity

            transaction = StockTransaction(
                material_id=material.id,
                transaction_type=transaction_type,
                quantity=quantity,
                reference=request.form.get("reference", "").strip()
            )

            db.session.add(transaction)
            db.session.commit()
            flash("Stock transaction recorded.", "success")
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")

        return redirect(url_for("main.stock"))

    return render_template(
        "stock.html",
        materials=Material.query.order_by(Material.name).all(),
        transactions=(
            StockTransaction.query
            .order_by(StockTransaction.transaction_date.desc())
            .limit(30)
            .all()
        )
    )


@main.route("/purchases", methods=["GET", "POST"])
def purchases():
    if request.method == "POST":
        try:
            order = PurchaseOrder(
                order_number=request.form["order_number"].strip(),
                supplier_id=int(request.form["supplier_id"]),
                material_id=int(request.form["material_id"]),
                order_quantity=number_from_form("order_quantity"),
                unit_price=float(request.form.get("unit_price", 0) or 0),
                order_date=date.fromisoformat(request.form["order_date"]),
                expected_date=(
                    date.fromisoformat(request.form["expected_date"])
                    if request.form.get("expected_date")
                    else None
                ),
                notes=request.form.get("notes", "").strip()
            )

            if order.unit_price < 0:
                raise ValueError("Unit price cannot be negative.")

            db.session.add(order)
            db.session.commit()
            flash("Purchase order created.", "success")
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("Purchase order number already exists.", "error")

        return redirect(url_for("main.purchases"))

    return render_template(
        "purchases.html",
        suppliers=Supplier.query.order_by(Supplier.name).all(),
        materials=Material.query.order_by(Material.name).all(),
        orders=PurchaseOrder.query.order_by(
            PurchaseOrder.order_date.desc()
        ).all(),
        today=date.today().isoformat()
    )


@main.route("/receipts", methods=["GET", "POST"])
def receipts():
    if request.method == "POST":
        try:
            order = db.session.get(
                PurchaseOrder,
                int(request.form["purchase_order_id"])
            )
            quantity = number_from_form("received_quantity")

            if order is None:
                raise ValueError("Select a valid purchase order.")

            already_received = sum(
                receipt.received_quantity
                for receipt in order.receipts
            )

            if already_received + quantity > order.order_quantity:
                raise ValueError(
                    "Total received quantity cannot exceed ordered quantity."
                )

            receipt = GoodsReceipt(
                receipt_number=request.form["receipt_number"].strip(),
                purchase_order=order,
                received_quantity=quantity,
                receipt_date=date.fromisoformat(
                    request.form["receipt_date"]
                ),
                notes=request.form.get("notes", "").strip()
            )

            db.session.add(receipt)

            if already_received + quantity == order.order_quantity:
                order.status = "Received"
            else:
                order.status = "Partially Received"

            db.session.commit()
            flash(
                "Goods receipt recorded. Send it for quality inspection.",
                "success"
            )
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("Receipt number already exists.", "error")

        return redirect(url_for("main.receipts"))

    pending_orders = PurchaseOrder.query.filter(
        PurchaseOrder.status != "Cancelled"
    ).order_by(PurchaseOrder.order_date.desc()).all()

    return render_template(
        "receipts.html",
        orders=pending_orders,
        receipts=GoodsReceipt.query.order_by(
            GoodsReceipt.receipt_date.desc()
        ).all(),
        today=date.today().isoformat()
    )


@main.route("/quality", methods=["GET", "POST"])
def quality():
    if request.method == "POST":
        try:
            receipt = db.session.get(
                GoodsReceipt,
                int(request.form["goods_receipt_id"])
            )

            if receipt is None:
                raise ValueError("Select a valid goods receipt.")

            if receipt.inspection is not None:
                raise ValueError("This receipt has already been inspected.")

            accepted = float(request.form.get("accepted_quantity", 0))
            rejected = float(request.form.get("rejected_quantity", 0))

            if accepted < 0 or rejected < 0:
                raise ValueError("Inspection quantities cannot be negative.")

            if abs(
                accepted + rejected - receipt.received_quantity
            ) > 0.000001:
                raise ValueError(
                    "Accepted plus rejected quantity must equal received quantity."
                )

            if accepted > 0 and rejected > 0:
                result = "Partial"
            elif accepted > 0:
                result = "Accepted"
            else:
                result = "Rejected"

            inspection = QualityInspection(
                goods_receipt=receipt,
                accepted_quantity=accepted,
                rejected_quantity=rejected,
                result=result,
                remarks=request.form.get("remarks", "").strip()
            )

            db.session.add(inspection)

            # Only accepted quantity enters usable inventory.
            if accepted > 0:
                material = receipt.purchase_order.material
                material.current_stock += accepted

                db.session.add(
                    StockTransaction(
                        material_id=material.id,
                        transaction_type="IN",
                        quantity=accepted,
                        reference=f"Quality accepted: {receipt.receipt_number}"
                    )
                )

            db.session.commit()
            flash(
                "Quality inspection saved. Accepted quantity was added to stock.",
                "success"
            )
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("This goods receipt has already been inspected.", "error")

        return redirect(url_for("main.quality"))

    uninspected_receipts = [
        receipt
        for receipt in GoodsReceipt.query.order_by(
            GoodsReceipt.receipt_date.desc()
        ).all()
        if receipt.inspection is None
    ]

    return render_template(
        "quality.html",
        receipts=uninspected_receipts,
        inspections=QualityInspection.query.order_by(
            QualityInspection.inspection_date.desc()
        ).all()
    )


@main.route("/production", methods=["GET", "POST"])
def production():
    if request.method == "POST":
        try:
            batch = ProductionBatch(
                batch_number=request.form["batch_number"].strip(),
                product_name=request.form["product_name"].strip(),
                production_date=date.fromisoformat(
                    request.form["production_date"]
                ),
                output_quantity=number_from_form("output_quantity"),
                status=request.form.get("status", "Completed"),
                notes=request.form.get("notes", "").strip()
            )

            material_ids = request.form.getlist("material_id")
            quantities = request.form.getlist("quantity_used")

            if len(material_ids) != len(quantities):
                raise ValueError("Check the material consumption entries.")

            consumption_rows = []

            for material_id, quantity_text in zip(
                material_ids,
                quantities
            ):
                if not material_id and not quantity_text:
                    continue

                material = db.session.get(Material, int(material_id))
                quantity = float(quantity_text)

                if material is None or quantity <= 0:
                    raise ValueError("Enter valid material consumption details.")

                if quantity > material.current_stock:
                    raise ValueError(
                        f"Not enough stock for {material.name}."
                    )

                consumption_rows.append((material, quantity))

            if not consumption_rows:
                raise ValueError(
                    "Add at least one raw material consumption entry."
                )

            db.session.add(batch)
            db.session.flush()

            for material, quantity in consumption_rows:
                material.current_stock -= quantity

                db.session.add(
                    ProductionConsumption(
                        batch_id=batch.id,
                        material_id=material.id,
                        quantity_used=quantity
                    )
                )

                db.session.add(
                    StockTransaction(
                        material_id=material.id,
                        transaction_type="OUT",
                        quantity=quantity,
                        reference=f"Production batch: {batch.batch_number}"
                    )
                )

            db.session.commit()
            flash(
                "Production batch saved and raw material stock updated.",
                "success"
            )
        except (ValueError, KeyError) as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("Batch number already exists.", "error")

        return redirect(url_for("main.production"))

    return render_template(
        "production.html",
        batches=ProductionBatch.query.order_by(
            ProductionBatch.production_date.desc()
        ).all(),
        materials=Material.query.order_by(Material.name).all(),
        consumptions=ProductionConsumption.query.all(),
        today=date.today().isoformat()
    )


@main.route("/reports")
def reports():
    materials = Material.query.order_by(Material.name).all()
    orders = PurchaseOrder.query.order_by(
        PurchaseOrder.order_date.desc()
    ).all()

    return render_template(
        "reports.html",
        materials=materials,
        orders=orders,
        total_stock=sum(item.current_stock for item in materials),
        low_stock=[
            item for item in materials
            if item.current_stock <= item.minimum_stock
        ]
    )


@main.route("/health")
def health():
    return {"status": "ok", "application": "PlantDesk"}, 200
