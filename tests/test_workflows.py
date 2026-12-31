import unittest

from app import create_app, db
from app.models import (
    GoodsReceipt,
    Material,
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

    def test_dashboard_shows_stock_chart_activity_and_alert_card(self):
        response = self.client.get("/")
        page = response.data

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Stock by material", page)
        self.assertIn(b"Recent stock activity", page)
        self.assertIn(b"Low-stock alerts", page)
        self.assertTrue(b"IN" in page or b"OUT" in page)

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
        self.assertAlmostEqual(
            material.current_stock,
            starting_stock + 12.5
        )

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
        receipt, material = self.create_receipt(
            "PO-TEST-001",
            "GRN-TEST-001"
        )
        starting_stock = material.current_stock

        response = self.client.post("/quality", data={
            "goods_receipt_id": str(receipt.id),
            "accepted_quantity": "7",
            "rejected_quantity": "3",
            "remarks": "Sample inspection",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(
            material.current_stock,
            starting_stock + 7
        )

        inspection = QualityInspection.query.filter_by(
            goods_receipt_id=receipt.id
        ).one()

        self.assertEqual(inspection.accepted_quantity, 7)
        self.assertEqual(inspection.rejected_quantity, 3)

    def test_quality_total_must_match_received_quantity(self):
        receipt, _material = self.create_receipt(
            "PO-TEST-002",
            "GRN-TEST-002"
        )

        response = self.client.post("/quality", data={
            "goods_receipt_id": str(receipt.id),
            "accepted_quantity": "7",
            "rejected_quantity": "2",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"must equal received quantity",
            response.data
        )

        self.assertEqual(
            QualityInspection.query.filter_by(
                goods_receipt_id=receipt.id
            ).count(),
            0,
        )

    def test_existing_module_pages_open(self):
        paths = (
            "/materials",
            "/suppliers",
            "/purchases",
            "/receipts",
            "/quality",
            "/stock",
            "/production",
            "/reports",
            "/health",
        )

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)

    def test_material_detail_page_loads(self):
        material = self.find_material()

        response = self.client.get(f"/materials/{material.id}")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Iron Ore", response.data)
        self.assertIn(b"Transaction history", response.data)


if __name__ == "__main__":
    unittest.main()

