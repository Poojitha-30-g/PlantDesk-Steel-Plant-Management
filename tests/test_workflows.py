import unittest

from app import create_app, db
from app.models import (
    GoodsReceipt,
    Material,
    ProductionBatch,
    ProductionConsumption,
    PurchaseOrder,
    QualityInspection,
    StockTransaction,
    Supplier,
)


class PlantDeskWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "SECRET_KEY": "test-key",
        })
        self.context = self.app.app_context()
        self.context.push()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def find_material(self):
        return Material.query.filter_by(material_code="RM-001").one()

    def test_dashboard_loads_with_sample_data(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dashboard", response.data)
        self.assertIn(b"Iron Ore", response.data)

    def test_stock_out_cannot_exceed_available_quantity(self):
        material = self.find_material()
        starting_stock = material.current_stock

        response = self.client.post("/stock", data={
            "material_id": str(material.id),
            "transaction_type": "OUT",
            "quantity": str(starting_stock + 1),
            "reference": "Test issue",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"cannot exceed available stock", response.data)
        self.assertEqual(material.current_stock, starting_stock)

    def test_stock_in_updates_balance_and_creates_transaction(self):
        material = self.find_material()
        starting_stock = material.current_stock
        material_id = material.id

        response = self.client.post("/stock", data={
            "material_id": str(material_id),
            "transaction_type": "IN",
            "quantity": "12.5",
            "reference": "Test receipt",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(material.current_stock, starting_stock + 12.5)
        movement = StockTransaction.query.filter_by(
            material_id=material_id,
            reference="Test receipt",
        ).one()
        self.assertEqual(movement.transaction_type, "IN")

    def create_receipt(self, order_number, receipt_number):
        supplier = Supplier.query.first()
        material = self.find_material()
        order = PurchaseOrder(
            order_number=order_number,
            supplier_id=supplier.id,
            material_id=material.id,
            order_quantity=20,
            unit_price=10,
        )
        db.session.add(order)
        db.session.flush()
        receipt = GoodsReceipt(
            receipt_number=receipt_number,
            purchase_order_id=order.id,
            received_quantity=10,
        )
        db.session.add(receipt)
        db.session.commit()
        return receipt, material

    def test_quality_inspection_adds_only_accepted_quantity(self):
        receipt, material = self.create_receipt("PO-TEST-001", "GRN-TEST-001")
        starting_stock = material.current_stock

        response = self.client.post("/quality", data={
            "goods_receipt_id": str(receipt.id),
            "accepted_quantity": "7",
            "rejected_quantity": "3",
            "remarks": "Sample inspection",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(material.current_stock, starting_stock + 7)
        inspection = QualityInspection.query.filter_by(
            goods_receipt_id=receipt.id
        ).one()
        self.assertEqual(inspection.accepted_quantity, 7)
        self.assertEqual(inspection.rejected_quantity, 3)

    def test_quality_total_must_match_received_quantity(self):
        receipt, _material = self.create_receipt("PO-TEST-002", "GRN-TEST-002")

        response = self.client.post("/quality", data={
            "goods_receipt_id": str(receipt.id),
            "accepted_quantity": "7",
            "rejected_quantity": "2",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"must equal received quantity", response.data)
        self.assertEqual(
            QualityInspection.query.filter_by(goods_receipt_id=receipt.id).count(),
            0,
        )


    def test_material_edit_updates_details_without_changing_stock(self):
        material = self.find_material()
        starting_stock = material.current_stock

        response = self.client.post(
            f"/materials/{material.id}/edit",
            data={
                "material_code": "RM-001-EDIT",
                "name": "Iron Ore Premium",
                "category": "Raw Material",
                "unit": "tonne",
                "minimum_stock": "125",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Material details updated successfully", response.data)
        self.assertEqual(material.material_code, "RM-001-EDIT")
        self.assertEqual(material.name, "Iron Ore Premium")
        self.assertEqual(material.minimum_stock, 125)
        self.assertEqual(material.current_stock, starting_stock)

    def test_material_edit_rejects_duplicate_code(self):
        material = self.find_material()
        other = Material.query.filter_by(material_code="RM-002").one()

        response = self.client.post(
            f"/materials/{material.id}/edit",
            data={
                "material_code": other.material_code,
                "name": "Changed name",
                "category": "Raw Material",
                "unit": "tonne",
                "minimum_stock": "100",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"already in use", response.data)
        self.assertEqual(material.name, "Iron Ore")

    def test_delete_material_with_stock_movement_requires_explicit_checkbox(self):
        material = Material(
            material_code="RM-TEST-CONFIRM",
            name="Confirmation test material",
            category="Test",
            unit="tonne",
            minimum_stock=5,
            current_stock=12,
        )
        db.session.add(material)
        db.session.flush()
        material_id = material.id
        db.session.add(StockTransaction(
            material_id=material_id,
            transaction_type="IN",
            quantity=12,
            reference="Confirmation test movement",
        ))
        db.session.commit()

        response = self.client.post(
            f"/materials/{material_id}/delete",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Confirm removal of those test movements", response.data)
        self.assertIsNotNone(db.session.get(Material, material_id))

    def test_delete_material_removes_confirmed_stock_movements_only(self):
        material = Material(
            material_code="RM-TEST-DELETE",
            name="Temporary test material",
            category="Test",
            unit="tonne",
            minimum_stock=5,
            current_stock=12,
        )
        db.session.add(material)
        db.session.flush()
        material_id = material.id
        db.session.add(StockTransaction(
            material_id=material_id,
            transaction_type="IN",
            quantity=12,
            reference="Temporary test movement",
        ))
        db.session.commit()

        response = self.client.post(
            f"/materials/{material_id}/delete",
            data={"remove_stock_transactions": "yes"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Temporary test material", response.data)
        self.assertIsNone(db.session.get(Material, material_id))
        self.assertEqual(
            StockTransaction.query.filter_by(material_id=material_id).count(),
            0,
        )
        self.assertIsNotNone(Material.query.filter_by(material_code="RM-001").first())

    def test_delete_material_blocks_purchase_receipt_and_quality_history(self):
        receipt, material = self.create_receipt(
            "PO-DELETE-BLOCK-001",
            "GRN-DELETE-BLOCK-001",
        )
        db.session.add(QualityInspection(
            goods_receipt_id=receipt.id,
            accepted_quantity=8,
            rejected_quantity=2,
            result="Partial",
            remarks="Test inspection",
        ))
        db.session.commit()

        response = self.client.post(
            f"/materials/{material.id}/delete",
            data={"remove_stock_transactions": "yes"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Delete blocked", response.data)
        self.assertIn(b"purchase order", response.data)
        self.assertIn(b"goods receipt", response.data)
        self.assertIn(b"quality check", response.data)
        self.assertIsNotNone(db.session.get(Material, material.id))

    def test_delete_material_blocks_production_consumption(self):
        material = self.find_material()
        batch = ProductionBatch(
            batch_number="BATCH-DELETE-001",
            product_name="Test product",
            output_quantity=1,
        )
        db.session.add(batch)
        db.session.flush()
        db.session.add(ProductionConsumption(
            batch_id=batch.id,
            material_id=material.id,
            quantity_used=1,
        ))
        db.session.commit()

        response = self.client.post(
            f"/materials/{material.id}/delete",
            data={"remove_stock_transactions": "yes"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"production consumption record", response.data)
        self.assertIsNotNone(db.session.get(Material, material.id))

    def test_material_detail_has_edit_delete_controls_and_confirmation(self):
        material = self.find_material()
        response = self.client.get(f"/materials/{material.id}")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Edit material", response.data)
        self.assertIn(b"Delete material", response.data)
        self.assertIn(b"confirmMaterialDelete", response.data)
        self.assertIn(b"Purchase orders", response.data)
        self.assertIn(b"Production records", response.data)

    def test_one_time_cleanup_removes_only_exact_poiuyg_demo_record(self):
        from app.seed import remove_confirmed_test_material

        test_material = Material(
            material_code="RM-005",
            name="poiuyg",
            category="flux",
            unit="tonne",
            minimum_stock=60,
            current_stock=20,
        )
        db.session.add(test_material)
        db.session.flush()
        material_id = test_material.id
        db.session.add(StockTransaction(
            material_id=material_id,
            transaction_type="IN",
            quantity=20,
            reference="Temporary test movement",
        ))
        db.session.commit()

        result = remove_confirmed_test_material("RM-005")

        self.assertIn("Removed test material RM-005", result)
        self.assertIsNone(db.session.get(Material, material_id))
        self.assertEqual(
            StockTransaction.query.filter_by(material_id=material_id).count(),
            0,
        )
        self.assertEqual(Material.query.count(), 4)
        self.assertIsNotNone(Material.query.filter_by(material_code="RM-001").first())

    def test_existing_module_pages_open(self):
        for path in (
            "/materials", "/suppliers", "/purchases", "/receipts",
            "/quality", "/stock", "/production", "/reports", "/health"
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)

    def test_material_detail_page_loads(self):
        material = self.find_material()
        response = self.client.get(f"/materials/{material.id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Iron Ore", response.data)
        self.assertIn(b"Transaction history", response.data)


    def test_dashboard_shows_stock_chart_activity_and_alert_card(self):
        response = self.client.get("/")
        page = response.data
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Stock by material", page)
        self.assertIn(b"Recent stock activity", page)
        self.assertIn(b"Low-stock alerts", page)
        self.assertTrue(b"IN" in page or b"OUT" in page)


if __name__ == "__main__":
    unittest.main()
