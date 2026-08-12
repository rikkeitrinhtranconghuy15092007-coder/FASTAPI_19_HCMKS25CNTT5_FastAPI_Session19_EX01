from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True)
    warehouse_name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)

    # Quan hệ 1-N: Một nhà kho chứa nhiều kiện hàng
    packages = relationship(
        "Package",
        back_populates="warehouse",
        cascade="all, delete-orphan",
    )


class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    package_code = Column(String(100), nullable=False, unique=True, index=True)
    weight = Column(Float, nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)

    # Quan hệ N-1: Nhiều kiện hàng thuộc về 1 nhà kho
    warehouse = relationship("Warehouse", back_populates="packages")

    # Quan hệ 1-1: Một kiện hàng có duy nhất 1 vận đơn
    # uselist=False bắt buộc để ORM trả về 1 object đơn thay vì list
    waybill = relationship(
        "Waybill",
        back_populates="package",
        uselist=False,
        cascade="all, delete-orphan",
    )


class Waybill(Base):
    __tablename__ = "waybills"

    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String(100), nullable=False, unique=True, index=True)
    shipping_status = Column(String(50), nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id"), nullable=False, unique=True)

    # Quan hệ 1-1: Vận đơn thuộc về đúng 1 kiện hàng
    package = relationship("Package", back_populates="waybill")
