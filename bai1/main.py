from datetime import datetime

from fastapi import Depends, FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import models
import schemas
import service
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Supply Chain Management API")

def build_envelope(success: bool, status_code: int, message: str, data=None, path: str = ""):
    return {
        "success": success,
        "status_code": status_code,
        "message": message,
        "data": data,
        "timestamp": datetime.now().isoformat(),
        "path": path,
    }


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(
        status_code=500,
        content=build_envelope(
            False, 500, "Lỗi hệ thống cơ sở dữ liệu. Vui lòng thử lại sau.",
            path=str(request.url.path),
        ),
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    error_map = {
        "DUPLICATE_PACKAGE_CODE": (409, "Mã kiện hàng (package_code) đã tồn tại trong hệ thống."),
        "WAREHOUSE_NOT_FOUND": (404, "Nhà kho tương ứng với warehouse_id không tồn tại."),
    }
    status_code, message = error_map.get(str(exc), (400, "Dữ liệu không hợp lệ."))
    return JSONResponse(
        status_code=status_code,
        content=build_envelope(False, status_code, message, path=str(request.url.path)),
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=build_envelope(
            False, 500, "Đã xảy ra lỗi không xác định trên hệ thống.",
            path=str(request.url.path),
        ),
    )


@app.post("/warehouses", status_code=status.HTTP_201_CREATED)
def create_warehouse(
    warehouse: schemas.WarehouseCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    new_warehouse = service.create_warehouse(db, warehouse)
    result = schemas.WarehouseDetailResponse.model_validate(new_warehouse)
    return build_envelope(
        True, 201, "Tạo nhà kho thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )


@app.get("/warehouses/{warehouse_id}", status_code=status.HTTP_200_OK)
def get_warehouse(warehouse_id: int, request: Request, db: Session = Depends(get_db)):
    warehouse = service.get_warehouse_detail(db, warehouse_id)
    if not warehouse:
        return JSONResponse(
            status_code=404,
            content=build_envelope(
                False, 404, f"Không tìm thấy nhà kho với id = {warehouse_id}.",
                path=str(request.url.path),
            ),
        )
    result = schemas.WarehouseDetailResponse.model_validate(warehouse)
    return build_envelope(
        True, 200, "Lấy thông tin chi tiết nhà kho thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )


@app.patch("/packages/{package_id}", status_code=status.HTTP_200_OK)
def patch_package(
    package_id: int,
    update_data: schemas.PackageUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    package = service.update_package(db, package_id, update_data)
    if package is None:
        return JSONResponse(
            status_code=404,
            content=build_envelope(
                False, 404, f"Không tìm thấy kiện hàng với id = {package_id}.",
                path=str(request.url.path),
            ),
        )
    result = schemas.PackageResponse.model_validate(package)
    return build_envelope(
        True, 200, "Cập nhật kiện hàng thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )


@app.delete("/waybills/{waybill_id}", status_code=status.HTTP_200_OK)
def delete_waybill(waybill_id: int, request: Request, db: Session = Depends(get_db)):
    deleted = service.delete_waybill(db, waybill_id)
    if deleted is None:
        return JSONResponse(
            status_code=404,
            content=build_envelope(
                False, 404, f"Không tìm thấy vận đơn với id = {waybill_id}.",
                path=str(request.url.path),
            ),
        )
    result = schemas.WaybillResponse.model_validate(deleted)
    return build_envelope(
        True, 200, "Xóa vận đơn thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )
