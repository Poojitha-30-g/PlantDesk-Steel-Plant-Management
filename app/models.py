from datetime import date, datetime

from app import db


class Supplier(db.Model):
    __tablename__ = "suppliers"

    id = db.Column(db.Integer, primary_key=True)
    supplier_code = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    contact_person = db.Column(db.String(100))
    phone = db.Column(db.String(25))
    email = db.Column(db.String(120))
    address = db.Column(db.String(250))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    purchase_orders = db.relationship(
        "PurchaseOrder",
        back_populates="supplier"
    )


class Material(db.Model):
    __tablename__ = "materials"

    id = db.Column(db.Integer, primary_key=True)
    material_code = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80))
    unit = db.Column(db.String(20), default="tonne")
    minimum_stock = db.Column(db.Float, nullable=False, default=0)
    current_stock = db.Column(db.Float, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    stock_transactions = db.relationship(
        "StockTransaction",
        back_populates="material"
    )


class StockTransaction(db.Model):
    __tablename__ = "stock_transactions"

    id = db.Column(db.Integer, primary_key=True)
    material_id = db.Column(
        db.Integer,
        db.ForeignKey("materials.id"),
        nullable=False
    )
    transaction_type = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    reference = db.Column(db.String(120))
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)

    material = db.relationship(
        "Material",
        back_populates="stock_transactions"
    )


class PurchaseOrder(db.Model):
    __tablename__ = "purchase_orders"

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(40), unique=True, nullable=False)
    supplier_id = db.Column(
        db.Integer,
        db.ForeignKey("suppliers.id"),
        nullable=False
    )
    material_id = db.Column(
        db.Integer,
        db.ForeignKey("materials.id"),
        nullable=False
    )
    order_quantity = db.Column(db.Float, nullable=False)
    unit_price = db.Column(db.Float, nullable=False, default=0)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    order_date = db.Column(db.Date, nullable=False, default=date.today)
    expected_date = db.Column(db.Date)
    notes = db.Column(db.String(500))

    supplier = db.relationship(
        "Supplier",
        back_populates="purchase_orders"
    )
    material = db.relationship("Material")
    receipts = db.relationship(
        "GoodsReceipt",
        back_populates="purchase_order"
    )


class GoodsReceipt(db.Model):
    __tablename__ = "goods_receipts"

    id = db.Column(db.Integer, primary_key=True)
    receipt_number = db.Column(db.String(40), unique=True, nullable=False)
    purchase_order_id = db.Column(
        db.Integer,
        db.ForeignKey("purchase_orders.id"),
        nullable=False
    )
    received_quantity = db.Column(db.Float, nullable=False)
    receipt_date = db.Column(db.Date, nullable=False, default=date.today)
    notes = db.Column(db.String(500))

    purchase_order = db.relationship(
        "PurchaseOrder",
        back_populates="receipts"
    )
    inspection = db.relationship(
        "QualityInspection",
        back_populates="goods_receipt",
        uselist=False
    )


class QualityInspection(db.Model):
    __tablename__ = "quality_inspections"

    id = db.Column(db.Integer, primary_key=True)
    goods_receipt_id = db.Column(
        db.Integer,
        db.ForeignKey("goods_receipts.id"),
        unique=True,
        nullable=False
    )
    accepted_quantity = db.Column(db.Float, nullable=False, default=0)
    rejected_quantity = db.Column(db.Float, nullable=False, default=0)
    result = db.Column(db.String(20), nullable=False)
    remarks = db.Column(db.String(500))
    inspection_date = db.Column(db.DateTime, default=datetime.utcnow)

    goods_receipt = db.relationship(
        "GoodsReceipt",
        back_populates="inspection"
    )


class ProductionBatch(db.Model):
    __tablename__ = "production_batches"

    id = db.Column(db.Integer, primary_key=True)
    batch_number = db.Column(db.String(40), unique=True, nullable=False)
    product_name = db.Column(db.String(120), nullable=False)
    production_date = db.Column(db.Date, nullable=False, default=date.today)
    output_quantity = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Completed")
    notes = db.Column(db.String(500))


class ProductionConsumption(db.Model):
    __tablename__ = "production_consumptions"

    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(
        db.Integer,
        db.ForeignKey("production_batches.id"),
        nullable=False
    )
    material_id = db.Column(
        db.Integer,
        db.ForeignKey("materials.id"),
        nullable=False
    )
    quantity_used = db.Column(db.Float, nullable=False)

    batch = db.relationship("ProductionBatch")
    material = db.relationship("Material")
