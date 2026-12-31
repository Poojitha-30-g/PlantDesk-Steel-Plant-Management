from app import db
from app.models import GoodsReceipt, Material, PurchaseOrder, ProductionConsumption, QualityInspection, Supplier, StockTransaction


def add_sample_data():
    suppliers = [
        Supplier(
            supplier_code="SUP-001",
            name="Coastal Minerals Supply",
            contact_person="Ravi Kumar",
            phone="9000000001",
            email="coastal@example.com",
            address="Visakhapatnam, Andhra Pradesh"
        ),
        Supplier(
            supplier_code="SUP-002",
            name="Eastern Industrial Traders",
            contact_person="Anita Rao",
            phone="9000000002",
            email="eastern@example.com",
            address="Vijayawada, Andhra Pradesh"
        )
    ]

    materials = [
        Material(
            material_code="RM-001",
            name="Iron Ore",
            category="Raw Material",
            current_stock=420,
            minimum_stock=100
        ),
        Material(
            material_code="RM-002",
            name="Coking Coal",
            category="Raw Material",
            current_stock=65,
            minimum_stock=80
        ),
        Material(
            material_code="RM-003",
            name="Limestone",
            category="Flux",
            current_stock=180,
            minimum_stock=50
        ),
        Material(
            material_code="RM-004",
            name="Steel Scrap",
            category="Raw Material",
            current_stock=95,
            minimum_stock=40
        )
    ]

    db.session.add_all(suppliers + materials)
    db.session.flush()

    sample_orders = [
        PurchaseOrder(
            order_number="PO-DEMO-001",
            supplier_id=suppliers[0].id,
            material_id=materials[0].id,
            order_quantity=250,
            unit_price=4200,
            status="Pending",
        ),
        PurchaseOrder(
            order_number="PO-DEMO-002",
            supplier_id=suppliers[1].id,
            material_id=materials[1].id,
            order_quantity=120,
            unit_price=3100,
            status="Partially Received",
        ),
        PurchaseOrder(
            order_number="PO-DEMO-003",
            supplier_id=suppliers[0].id,
            material_id=materials[2].id,
            order_quantity=80,
            unit_price=1800,
            status="Pending",
        ),
    ]
    db.session.add_all(sample_orders)
    db.session.flush()

    db.session.add(
        GoodsReceipt(
            receipt_number="GRN-DEMO-001",
            purchase_order_id=sample_orders[1].id,
            received_quantity=40,
            notes="Fictional sample delivery",
        )
    )

    for material in materials:
        if material.current_stock > 0:
            db.session.add(
                StockTransaction(
                    material_id=material.id,
                    transaction_type="IN",
                    quantity=material.current_stock,
                    reference="Opening sample balance"
                )
            )

    db.session.commit()


def remove_confirmed_test_material(material_code):
    """Remove only the known poiuyg demo record and its stock movements.

    Other linked business records cause a safe refusal. This helper is intended
    for a one-time Render environment-variable-triggered cleanup.
    """
    if material_code != "RM-005":
        return "Cleanup refused: only RM-005 is an approved cleanup target."

    material = Material.query.filter_by(material_code="RM-005").first()
    if material is None:
        return "Cleanup skipped: RM-005 is already absent."
    if material.name.strip().casefold() != "poiuyg":
        return "Cleanup refused: RM-005 does not match the expected test name poiuyg."

    purchase_orders = PurchaseOrder.query.filter_by(material_id=material.id).count()
    goods_receipts = (
        GoodsReceipt.query.join(PurchaseOrder)
        .filter(PurchaseOrder.material_id == material.id).count()
    )
    quality_checks = (
        QualityInspection.query.join(GoodsReceipt)
        .join(PurchaseOrder)
        .filter(PurchaseOrder.material_id == material.id).count()
    )
    production_records = ProductionConsumption.query.filter_by(
        material_id=material.id
    ).count()
    if purchase_orders or goods_receipts or quality_checks or production_records:
        return (
            "Cleanup blocked: RM-005 has linked purchase orders, goods receipts, "
            "quality checks or production records. No records were removed."
        )

    movements = StockTransaction.query.filter_by(material_id=material.id).count()
    StockTransaction.query.filter_by(material_id=material.id).delete(
        synchronize_session=False
    )
    db.session.delete(material)
    db.session.commit()
    return f"Removed test material RM-005 (poiuyg) and {movements} linked stock movement(s)."
