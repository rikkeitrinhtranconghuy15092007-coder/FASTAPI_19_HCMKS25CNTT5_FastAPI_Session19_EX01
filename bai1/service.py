from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import models
import schemas


def find_warehouse_by_id(db: Session, warehouse_id: int):
    return db.query(models.Warehouse).filter(models.Warehouse.id == warehouse_id).first()


def find_package_by_id(db: Session, package_id: int):
    return db.query(models.Package).filter(models.Package.id == package_id).first()


def find_waybill_by_id(db: Session, waybill_id: int):
    return db.query(models.Waybill).filter(models.Waybill.id == waybill_id).first()


def package_code_exists(db: Session, package_code: str, exclude_id: int = None) -> bool:
    query = db.query(models.Package).filter(models.Package.package_code == package_code)
    if exclude_id is not None:
        query = query.filter(models.Package.id != exclude_id)
    return query.first() is not None


def create_warehouse(db: Session, warehouse_data: schemas.WarehouseCreate) -> models.Warehouse:
    try:
        new_warehouse = models.Warehouse(**warehouse_data.model_dump())
        db.add(new_warehouse)
        db.commit()
        db.refresh(new_warehouse)
        return new_warehouse
    except SQLAlchemyError:
        db.rollback()
        raise


def get_warehouse_detail(db: Session, warehouse_id: int):
    # ORM tự động lồng ghép danh sách packages thông qua relationship, không cần query lặp
    return find_warehouse_by_id(db, warehouse_id)


def update_package(db: Session, package_id: int, update_data: schemas.PackageUpdate):
    package = find_package_by_id(db, package_id)
    if not package:
        return None

    update_fields = update_data.model_dump(exclude_unset=True)

    # Validate nghiệp vụ TRƯỚC khi ghi dữ liệu (không cần rollback vì chưa commit gì)
    if "package_code" in update_fields:
        if package_code_exists(db, update_fields["package_code"], exclude_id=package_id):
            raise ValueError("DUPLICATE_PACKAGE_CODE")

    if "warehouse_id" in update_fields:
        if not find_warehouse_by_id(db, update_fields["warehouse_id"]):
            raise ValueError("WAREHOUSE_NOT_FOUND")

    try:
        for key, value in update_fields.items():
            setattr(package, key, value)

        db.commit()
        db.refresh(package)
        return package
    except SQLAlchemyError:
        db.rollback()
        raise


def delete_waybill(db: Session, waybill_id: int):
    waybill = find_waybill_by_id(db, waybill_id)
    if not waybill:
        return None

    try:
        db.delete(waybill)
        db.commit()
        return waybill
    except SQLAlchemyError:
        db.rollback()
        raise
