from app import db
from app.models import Material, Supplier, StockTransaction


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
